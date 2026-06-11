const API = {
  token(){ return localStorage.getItem('ve_token') },
  getToken(){ return localStorage.getItem('ve_token') },
  user(){ try{return JSON.parse(localStorage.getItem('ve_user')||'null')}catch{return null} },
  setAuth(token,user){ localStorage.setItem('ve_token',token); localStorage.setItem('ve_user',JSON.stringify(user)); },
  clear(){ localStorage.removeItem('ve_token'); localStorage.removeItem('ve_user'); },
  guard(){ if(!this.token()) location.href='/login'; },
  async request(method,url,body,auth=true){
    const headers={'Content-Type':'application/json'};
    if(auth && this.token()) headers.Authorization='Bearer '+this.token();
    const res=await fetch(url,{method,headers,body:body?JSON.stringify(body):undefined});
    const raw=await res.text(); let data; try{data=raw?JSON.parse(raw):{}}catch{throw new Error(raw||'Invalid server response')}
    if(!res.ok) throw new Error(data.detail||'Request failed');
    return data;
  },
  get(url){return this.request('GET',url,null,true)},
  post(url,body,auth=true){return this.request('POST',url,body,auth)},
  put(url, body) {
    return this.request("PUT", url, body, true);
  }
};

/* ============================================================
   Premium Sidebar Initialization
   ============================================================ */
function initApp() {
  API.guard();
  setupSidebar();
}

function setupSidebar() {
  const sidebarEl  = document.getElementById('sidebarNav');
  const overlayEl  = document.getElementById('sidebarOverlay');
  const toggleBtn  = document.getElementById('sidebarToggle');
  
  if (toggleBtn && sidebarEl && overlayEl) {
    toggleBtn.addEventListener('click', () => {
      sidebarEl.classList.toggle('open');
      overlayEl.classList.toggle('open');
    });
    
    overlayEl.addEventListener('click', () => {
      sidebarEl.classList.remove('open');
      overlayEl.classList.remove('open');
    });
  }

  // Active Page Highlighting
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar .nav-link').forEach(link => {
    const href = link.getAttribute('href');
    if (href === path || (href !== '/dashboard' && path.startsWith(href))) {
      link.classList.add('active');
    } else {
      link.classList.remove('active');
    }
  });

  // User Profile Injection
  const user = API.user();
  if (user) {
    const initials = user.full_name
      ? user.full_name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
      : user.username
        ? user.username.slice(0, 2).toUpperCase()
        : '?';
    const displayName = user.full_name || user.username || 'User';
    const displayEmail = user.email || '';

    const avatarEl = document.getElementById('sidebarUserAvatar');
    const nameEl = document.getElementById('sidebarUserName');
    const emailEl = document.getElementById('sidebarUserEmail');

    if (avatarEl) avatarEl.textContent = initials;
    if (nameEl) nameEl.textContent = displayName;
    if (emailEl) emailEl.textContent = displayEmail;
  }
}
