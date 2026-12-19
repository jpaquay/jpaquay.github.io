/**
 * Admin Post Editor JS Logic
 * Integrates Google Identity Services / Firebase Auth & GitHub Octokit API
 */

const ALLOWED_ADMINS = [
  'jpaquay@gmail.com',
  'jerome@netdev.be'
];

const REPO_OWNER = 'jpaquay';
const REPO_NAME = 'jpaquay.github.io';
const POSTS_DIR = '_posts';

let currentUser = null;
let githubToken = sessionStorage.getItem('admin_gh_token') || '';
let easyMDE = null;
let currentEditingPost = null; // null for new post, path string for existing post

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  initEditor();
  initAuth();
  initEventListeners();
});

function initEditor() {
  const textarea = document.getElementById('post-content');
  if (textarea && typeof EasyMDE !== 'undefined') {
    easyMDE = new EasyMDE({
      element: textarea,
      spellChecker: false,
      autosave: {
        enabled: true,
        uniqueId: 'admin_post_draft',
        delay: 10000,
      },
      placeholder: 'Write your post content in Markdown here...',
      status: ['autosave', 'lines', 'words', 'cursor']
    });
  }
}

function initAuth() {
  // Check local storage for existing session
  const storedUser = localStorage.getItem('admin_user');
  if (storedUser) {
    try {
      const user = JSON.parse(storedUser);
      if (ALLOWED_ADMINS.includes(user.email)) {
        setAuthenticatedUser(user);
        return;
      }
    } catch (e) {
      localStorage.removeItem('admin_user');
    }
  }

  // Initialize Google Identity Services (client ID injected via runtime config)
  const clientId = window.GOOGLE_CLIENT_ID || '';
  const gIdContainer = document.getElementById('g_id_onload');
  if (clientId && window.google && google.accounts && google.accounts.id) {
    google.accounts.id.initialize({
      client_id: clientId,
      callback: handleGoogleSignIn
    });
    if (gIdContainer) {
      google.accounts.id.renderButton(
        gIdContainer,
        { theme: 'outline', size: 'large', width: 280 }
      );
    }
  } else if (gIdContainer) {
    gIdContainer.style.display = 'none';
  }
}

function isSafeHttpsUrl(url) {
  if (!url || typeof url !== 'string') return false;
  try {
    const parsed = new URL(url);
    return parsed.protocol === 'https:';
  } catch (e) {
    return false;
  }
}

function handleGoogleSignIn(response) {
  try {
    const payload = parseJwt(response.credential);
    const email = typeof payload.email === 'string' ? payload.email.toLowerCase() : '';

    if (payload.email_verified === true && ALLOWED_ADMINS.includes(email)) {
      const user = {
        name: payload.name || email,
        email: email,
        picture: isSafeHttpsUrl(payload.picture) ? payload.picture : ''
      };
      localStorage.setItem('admin_user', JSON.stringify(user));
      setAuthenticatedUser(user);
      showToast(`Welcome back, ${user.name}!`);
    } else {
      showToast(`Access Denied: ${email || 'account'} is not an authorized admin.`, true);
    }
  } catch (err) {
    console.error('Auth error:', err);
    showToast('Failed to sign in with Google.', true);
  }
}

function parseJwt(token) {
  const base64Url = token.split('.')[1];
  const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
  const jsonPayload = decodeURIComponent(atob(base64).split('').map(c => {
    return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
  }).join(''));
  return JSON.parse(jsonPayload);
}

function setAuthenticatedUser(user) {
  currentUser = user;
  document.getElementById('auth-section').classList.add('hidden');
  document.getElementById('admin-app').classList.remove('hidden');

  document.getElementById('user-display-name').textContent = user.name;
  document.getElementById('user-email').textContent = user.email;
  if (isSafeHttpsUrl(user.picture)) {
    document.getElementById('user-avatar').src = user.picture;
  }

  if (githubToken) {
    document.getElementById('gh-token-input').value = githubToken;
    loadPostsList();
  } else {
    showToast('Please provide a GitHub Personal Access Token to manage repository posts.');
  }
}

function initEventListeners() {
  document.getElementById('btn-demo-auth')?.addEventListener('click', () => {
    window.handleDemoLogin();
  });

  document.getElementById('btn-logout')?.addEventListener('click', () => {
    localStorage.removeItem('admin_user');
    currentUser = null;
    document.getElementById('admin-app').classList.add('hidden');
    document.getElementById('auth-section').classList.remove('hidden');
  });

  document.getElementById('btn-switch-user')?.addEventListener('click', () => {
    localStorage.removeItem('admin_user');
    currentUser = null;
    document.getElementById('admin-app').classList.add('hidden');
    document.getElementById('auth-section').classList.remove('hidden');
    showToast('Signed out. Select or enter an account to switch.');
  });

  document.getElementById('btn-save-token')?.addEventListener('click', () => {
    const token = document.getElementById('gh-token-input').value.trim();
    if (token) {
      githubToken = token;
      sessionStorage.setItem('admin_gh_token', token);
      showToast('GitHub Token saved!');
      loadPostsList();
    }
  });

  document.getElementById('btn-new-post')?.addEventListener('click', resetEditor);

  document.getElementById('post-form')?.addEventListener('submit', handlePostSubmit);

  const postsListBody = document.getElementById('posts-list-body');
  if (postsListBody) {
    postsListBody.addEventListener('click', (e) => {
      const editBtn = e.target.closest('.btn-edit-post');
      if (editBtn) {
        const path = editBtn.getAttribute('data-path');
        const sha = editBtn.getAttribute('data-sha');
        if (path && sha) {
          editPost(path, sha);
        }
      }
    });
  }
}

window.handleDemoLogin = function() {
  if (window.google && google.accounts && google.accounts.id) {
    google.accounts.id.prompt();
  } else {
    showToast('Google Identity Services is required to sign in.', true);
  }
};

function getOctokitHeaders() {
  return {
    'Accept': 'application/vnd.github.v3+json',
    'Authorization': `token ${githubToken}`
  };
}

function renderStatusRow(tbody, text, styles = {}) {
  const tr = document.createElement('tr');
  const td = document.createElement('td');
  td.colSpan = 4;
  Object.assign(td.style, styles);
  td.textContent = text;
  tr.appendChild(td);
  tbody.replaceChildren(tr);
}

function encodeRepoPath(path) {
  return String(path)
    .split('/')
    .map(segment => encodeURIComponent(segment))
    .join('/');
}

function isValidPostPath(path) {
  if (typeof path !== 'string') return false;
  if (!path.startsWith(`${POSTS_DIR}/`)) return false;
  const segments = path.split('/');
  return segments.every(seg => seg && seg !== '.' && seg !== '..');
}

async function loadPostsList() {
  const tbody = document.getElementById('posts-list-body');
  if (!tbody) return;

  renderStatusRow(tbody, 'Loading posts from GitHub...', { textAlign: 'center' });

  try {
    const res = await fetch(`https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/contents/${POSTS_DIR}`, {
      headers: getOctokitHeaders()
    });

    if (!res.ok) {
      throw new Error(`GitHub API error: ${res.statusText}`);
    }

    const files = await res.json();
    const markdownFiles = files.filter(f => f.name.endsWith('.md') || f.name.endsWith('.markdown'));

    if (markdownFiles.length === 0) {
      renderStatusRow(tbody, 'No posts found.');
      return;
    }

    markdownFiles.sort((a, b) => b.name.localeCompare(a.name));

    const frag = document.createDocumentFragment();
    markdownFiles.forEach(file => {
      const tr = document.createElement('tr');

      // Extract date & title preview from filename (YYYY-MM-DD-title.md)
      const nameParts = file.name.replace(/\.(md|markdown)$/, '').split('-');
      let dateStr = 'N/A';
      let titleStr = file.name;
      if (nameParts.length >= 4) {
        dateStr = nameParts.slice(0, 3).join('-');
        titleStr = nameParts.slice(3).join(' ');
      }

      const titleTd = document.createElement('td');
      const strong = document.createElement('strong');
      strong.textContent = titleStr;
      titleTd.appendChild(strong);
      titleTd.appendChild(document.createElement('br'));
      const small = document.createElement('small');
      small.style.color = '#64748b';
      small.textContent = file.name;
      titleTd.appendChild(small);

      const dateTd = document.createElement('td');
      dateTd.textContent = dateStr;

      const statusTd = document.createElement('td');
      const badge = document.createElement('span');
      badge.className = 'status-badge status-published';
      badge.textContent = 'Published';
      statusTd.appendChild(badge);

      const actionTd = document.createElement('td');
      const editBtn = document.createElement('button');
      editBtn.type = 'button';
      editBtn.className = 'admin-btn admin-btn-secondary admin-btn-sm btn-edit-post';
      editBtn.setAttribute('data-path', String(file.path || ''));
      editBtn.setAttribute('data-sha', String(file.sha || ''));
      editBtn.textContent = 'Edit';
      actionTd.appendChild(editBtn);

      tr.appendChild(titleTd);
      tr.appendChild(dateTd);
      tr.appendChild(statusTd);
      tr.appendChild(actionTd);
      frag.appendChild(tr);
    });
    tbody.replaceChildren(frag);
  } catch (err) {
    console.error('Failed to load posts:', err);
    renderStatusRow(tbody, `Error loading posts: ${err.message}. Please check your GitHub Token.`, { color: 'red' });
  }
}

async function editPost(path, sha) {
  try {
    if (!isValidPostPath(path)) {
      throw new Error('Invalid post path');
    }
    showToast('Fetching post content...');
    const res = await fetch(`https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/contents/${encodeRepoPath(path)}`, {
      headers: getOctokitHeaders()
    });

    if (!res.ok) throw new Error('Failed to fetch file content');

    const data = await res.json();
    const content = decodeURIComponent(escape(atob(data.content)));

    currentEditingPost = { path: data.path, sha: data.sha };

    // Parse Front-Matter
    const parsed = parseFrontMatter(content);

    document.getElementById('post-title').value = parsed.attributes.title || '';
    document.getElementById('post-date').value = parsed.attributes.date || path.split('/').pop().substring(0, 10);
    document.getElementById('post-subtitle').value = parsed.attributes.subtitle || '';
    document.getElementById('post-tags').value = Array.isArray(parsed.attributes.tags)
      ? parsed.attributes.tags.join(', ')
      : (parsed.attributes.tags || '');

    if (easyMDE) {
      easyMDE.value(parsed.body);
    } else {
      document.getElementById('post-content').value = parsed.body;
    }

    document.getElementById('editor-heading').textContent = `Edit Post: ${path.split('/').pop()}`;
    document.getElementById('post-form-section').scrollIntoView({ behavior: 'smooth' });
    showToast('Post loaded into editor');
  } catch (err) {
    console.error(err);
    showToast(`Error: ${err.message}`, true);
  }
}

async function handlePostSubmit(e) {
  e.preventDefault();

  if (!githubToken) {
    showToast('Please enter and save a GitHub Personal Access Token first!', true);
    return;
  }

  const title = document.getElementById('post-title').value.trim();
  const dateStr = document.getElementById('post-date').value || new Date().toISOString().split('T')[0];
  const subtitle = document.getElementById('post-subtitle').value.trim();
  const tagsStr = document.getElementById('post-tags').value.trim();
  const body = easyMDE ? easyMDE.value() : document.getElementById('post-content').value;

  if (!title) {
    showToast('Title is required!', true);
    return;
  }

  if (!/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) {
    showToast('Publish date must use YYYY-MM-DD format.', true);
    return;
  }

  // Build Front-Matter YAML using JSON string encoding (escapes \, ", newlines, and control chars)
  const tags = tagsStr ? tagsStr.split(',').map(t => t.trim()).filter(Boolean) : [];
  let frontMatter = `---\nlayout: post\ntitle: ${JSON.stringify(title)}\n`;
  if (subtitle) frontMatter += `subtitle: ${JSON.stringify(subtitle)}\n`;
  if (tags.length) frontMatter += `tags: [${tags.map(t => JSON.stringify(t)).join(', ')}]\n`;
  frontMatter += `readtime: true\n---\n\n`;

  const fullContent = frontMatter + body;
  const slug = title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '') || 'untitled';
  const fileName = `${dateStr}-${slug}.md`;
  const targetPath = currentEditingPost ? currentEditingPost.path : `${POSTS_DIR}/${fileName}`;

  if (!isValidPostPath(targetPath)) {
    showToast('Invalid target post path.', true);
    return;
  }

  const payload = {
    message: currentEditingPost ? `Update post: ${title}` : `Create post: ${title}`,
    content: btoa(unescape(encodeURIComponent(fullContent))),
    branch: 'master'
  };

  if (currentEditingPost) {
    payload.sha = currentEditingPost.sha;
  }

  try {
    showToast('Committing changes to GitHub...');
    const res = await fetch(`https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/contents/${encodeRepoPath(targetPath)}`, {
      method: 'PUT',
      headers: getOctokitHeaders(),
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.message || 'GitHub API commit error');
    }

    showToast(currentEditingPost ? 'Post updated successfully!' : 'Post created successfully!');
    resetEditor();
    loadPostsList();
  } catch (err) {
    console.error(err);
    showToast(`Commit failed: ${err.message}`, true);
  }
}

function resetEditor() {
  currentEditingPost = null;
  document.getElementById('editor-heading').textContent = 'Create New Post';
  document.getElementById('post-form').reset();
  document.getElementById('post-date').value = new Date().toISOString().split('T')[0];
  if (easyMDE) easyMDE.value('');
}

function parseFrontMatter(text) {
  const regex = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/;
  const match = text.match(regex);
  if (!match) {
    return { attributes: {}, body: text };
  }

  const yamlRaw = match[1];
  const body = match[2];
  const attributes = {};

  yamlRaw.split('\n').forEach(line => {
    const colonIdx = line.indexOf(':');
    if (colonIdx !== -1) {
      const key = line.slice(0, colonIdx).trim();
      let val = line.slice(colonIdx + 1).trim();
      // Simple string parsing
      if (val.startsWith('"') && val.endsWith('"')) val = val.slice(1, -1);
      if (val.startsWith('[') && val.endsWith(']')) {
        val = val.slice(1, -1).split(',').map(s => s.trim().replace(/^["']|["']$/g, ''));
      }
      attributes[key] = val;
    }
  });

  return { attributes, body };
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/[&<>"']/g, function(m) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[m];
  });
}

function showToast(msg, isError = false) {
  const toast = document.getElementById('admin-toast');
  if (!toast) return;
  toast.textContent = msg;
  toast.style.backgroundColor = isError ? '#ef4444' : '#1e293b';
  toast.classList.remove('hidden');
  setTimeout(() => {
    toast.classList.add('hidden');
  }, 4000);
}
