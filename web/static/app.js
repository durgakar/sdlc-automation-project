(function () {
  const jiraInput = document.getElementById('jiraInput');
  const runBtn = document.getElementById('runBtn');
  const demoBtn = document.getElementById('demoBtn');
  const runError = document.getElementById('runError');
  const runLoading = document.getElementById('runLoading');
  const pipelineSection = document.getElementById('pipelineSection');
  const resultsSection = document.getElementById('resultsSection');
  const epicCard = document.getElementById('epicCard');
  const categoriesGrid = document.getElementById('categoriesGrid');

  function showError(msg) {
    runError.textContent = msg;
    runError.classList.add('visible');
  }

  function hideError() {
    runError.classList.remove('visible');
  }

  function setLoading(on) {
    runLoading.hidden = !on;
    runBtn.disabled = on;
    demoBtn.disabled = on;
  }

  function setPipelineSteps(step1, step2, step3) {
    pipelineSection.hidden = false;
    const steps = document.querySelectorAll('.pipeline .step');
    const connectors = document.querySelectorAll('.step-connector');
    [step1, step2, step3].forEach((done, i) => {
      steps[i].classList.toggle('done', done);
      steps[i].classList.toggle('active', !done && (i === 0 || (i > 0 && [step1, step2, step3][i - 1])));
      if (connectors[i]) connectors[i].classList.toggle('done', done);
    });
    if (step3) {
      steps[2].classList.add('done');
      if (connectors[1]) connectors[1].classList.add('done');
    }
  }

  function renderEpic(epic) {
    if (!epic) return;
    epicCard.innerHTML = `
      <div class="epic-key">${escapeHtml(epic.key || '')}</div>
      <div class="epic-summary">${escapeHtml(epic.summary || '')}</div>
      ${epic.description ? `<p class="epic-meta">${escapeHtml(epic.description.slice(0, 300))}${epic.description.length > 300 ? '…' : ''}</p>` : ''}
      <div class="epic-meta">${escapeHtml(epic.issuetype || '')} · ${escapeHtml(epic.status || '')} · ${escapeHtml(epic.priority || '')}</div>
    `;
    epicCard.hidden = false;
  }

  function renderCategories(data) {
    const order = data.category_order || ['SECURITY', 'RELIABILITY', 'PERFORMANCE', 'FUNCTIONALITY'];
    const categories = data.categories || {};
    const labels = {
      SECURITY: 'Security',
      RELIABILITY: 'Reliability',
      PERFORMANCE: 'Performance',
      FUNCTIONALITY: 'Functionality',
    };
    categoriesGrid.innerHTML = order.map(cat => {
      const tasks = categories[cat] || [];
      const tasksHtml = tasks.map(t => `
        <div class="task-card">
          <div class="task-key">${escapeHtml(t.key || '')}</div>
          <div class="task-summary">${escapeHtml(t.summary || '')}</div>
          ${t.description ? `<div class="task-description">${escapeHtml(t.description)}</div>` : ''}
          <div class="task-meta">${escapeHtml(t.issuetype || '')} · ${escapeHtml(t.status || '')}</div>
        </div>
      `).join('');
      return `
        <div class="category-column ${cat.toLowerCase()}">
          <div class="category-header">${labels[cat] || cat}<span class="category-count">(${tasks.length})</span></div>
          <div class="category-tasks">${tasksHtml || '<div class="task-card">No tasks</div>'}</div>
        </div>
      `;
    }).join('');
    resultsSection.hidden = false;
  }

  function escapeHtml(s) {
    const div = document.createElement('div');
    div.textContent = s;
    return div.innerHTML;
  }

  async function runPipeline() {
    const input = (jiraInput && jiraInput.value || '').trim();
    if (!input) {
      showError('Enter an Epic key or JIRA URL.');
      return;
    }
    hideError();
    setLoading(true);
    setPipelineSteps(false, false, false);

    const body = {
      jira_input: input,
      jira_base_url: document.getElementById('jiraBaseUrl')?.value?.trim() || undefined,
      jira_email: document.getElementById('jiraEmail')?.value?.trim() || undefined,
      jira_api_token: document.getElementById('jiraToken')?.value?.trim() || undefined,
    };
    if (!body.jira_base_url) delete body.jira_base_url;
    if (!body.jira_email) delete body.jira_email;
    if (!body.jira_api_token) delete body.jira_api_token;

    try {
      setPipelineSteps(true, false, false);
      const res = await fetch('/api/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      const data = await res.json().catch(() => ({}));
      setPipelineSteps(true, true, false);

      if (!res.ok) {
        showError(data.error || data.detail || `Request failed: ${res.status}`);
        setLoading(false);
        return;
      }
      setPipelineSteps(true, true, true);
      renderEpic(data.epic);
      renderCategories(data);
    } catch (e) {
      showError(e.message || 'Network error');
    } finally {
      setLoading(false);
    }
  }

  async function loadDemo() {
    hideError();
    setLoading(true);
    pipelineSection.hidden = false;
    setPipelineSteps(false, false, false);

    try {
      setPipelineSteps(true, false, false);
      const res = await fetch('/api/demo');
      const data = await res.json();
      setPipelineSteps(true, true, false);
      if (!res.ok) {
        showError(data.error || 'Demo failed');
        return;
      }
      setPipelineSteps(true, true, true);
      renderEpic(data.epic);
      renderCategories(data);
    } catch (e) {
      showError(e.message || 'Network error');
    } finally {
      setLoading(false);
    }
  }

  runBtn.addEventListener('click', runPipeline);
  demoBtn.addEventListener('click', loadDemo);
  jiraInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') runPipeline();
  });
})();
