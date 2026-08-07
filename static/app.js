const sourceRadios = document.querySelectorAll('input[name="source"]');
const manualGroup = document.getElementById('manual-input-group');
const jiraGroup = document.getElementById('jira-input-group');
const requirementText = document.getElementById('requirementText');
const jiraIssueKey = document.getElementById('jiraIssueKey');
const reviewBtn = document.getElementById('reviewBtn');
const statusEl = document.getElementById('status');
const resultPanel = document.getElementById('resultPanel');

const scoreEl = document.getElementById('score');
const summaryEl = document.getElementById('summary');

const listRefs = {
  missingRoles: document.getElementById('missingRoles'),
  missingItems: document.getElementById('missingItems'),
  ambiguities: document.getElementById('ambiguities'),
  correctnessIssues: document.getElementById('correctnessIssues'),
  questions: document.getElementById('questions'),
  recommendations: document.getElementById('recommendations')
};

function getSource() {
  return [...sourceRadios].find((radio) => radio.checked)?.value || 'manual';
}

function setSourceUI(source) {
  if (source === 'jira') {
    manualGroup.classList.add('hidden');
    jiraGroup.classList.remove('hidden');
  } else {
    jiraGroup.classList.add('hidden');
    manualGroup.classList.remove('hidden');
  }
}

function renderList(element, items) {
  element.innerHTML = '';
  if (!items || items.length === 0) {
    const li = document.createElement('li');
    li.textContent = 'None';
    element.appendChild(li);
    return;
  }

  items.forEach((item) => {
    const li = document.createElement('li');
    li.textContent = item;
    element.appendChild(li);
  });
}

sourceRadios.forEach((radio) => {
  radio.addEventListener('change', () => setSourceUI(getSource()));
});

reviewBtn.addEventListener('click', async () => {
  statusEl.classList.remove('error');
  statusEl.textContent = 'Running review...';
  resultPanel.classList.add('hidden');

  const source = getSource();
  const payload = { source };

  if (source === 'jira') {
    payload.jira_issue_key = jiraIssueKey.value.trim();
  } else {
    payload.requirement_text = requirementText.value.trim();
  }

  try {
    const response = await fetch('/api/review', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Review failed');
    }

    const review = data.review;
    scoreEl.textContent = review.overall_score;
    summaryEl.textContent = review.summary;

    renderList(listRefs.missingRoles, review.missing_roles);
    renderList(listRefs.missingItems, review.missing_items);
    renderList(listRefs.ambiguities, review.ambiguities);
    renderList(listRefs.correctnessIssues, review.correctness_issues);
    renderList(listRefs.questions, review.clarifying_questions);
    renderList(listRefs.recommendations, review.recommendations);

    resultPanel.classList.remove('hidden');
    statusEl.textContent = 'Review complete.';
  } catch (error) {
    statusEl.classList.add('error');
    statusEl.textContent = `Error: ${error.message}`;
  }
});

setSourceUI(getSource());
