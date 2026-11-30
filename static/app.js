const $ = (s) => document.querySelector(s);
let currentView = "all";
let currentCategory = "All";
let debounce;

function escapeHtml(value="") {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function prettyDate(value) {
  if (!value) return "No date";
  return new Date(value + "T00:00:00").toLocaleDateString("en-IN",{day:"2-digit",month:"short",year:"numeric"});
}
async function loadStats() {
  const res = await fetch("/api/stats");
  const data = await res.json();
  $("#total-stat").textContent = data.total;
  $("#upcoming-stat").textContent = data.upcoming;
}
async function loadNotices() {
  const params = new URLSearchParams({q:$("#search").value, category:currentCategory, upcoming:currentView==="upcoming"});
  const res = await fetch("/api/notices?" + params);
  const data = await res.json();
  const list = $("#notice-list");
  if (!data.notices.length) {
    list.innerHTML = '<div class="empty"><b>No notices found</b>Try a different search or add a notice to get started.</div>';
    return;
  }
  list.innerHTML = data.notices.map(n => {
    let deadline = '<div class="deadline"><small>DEADLINE</small><b>No deadline</b></div>';
    if (n.deadline) {
      const days = n.days_left;
      const dayText = days < 0 ? "Past deadline" : days === 0 ? "Due today" : `${days} days left`;
      deadline = `<div class="deadline"><small>DEADLINE · ${prettyDate(n.deadline)}</small><b>${prettyDate(n.deadline).split(" ").slice(0,2).join(" ")}</b><span class="days ${days<0?"overdue":""}">${dayText}</span></div>`;
    }
    return `<article class="notice-card"><div><div class="notice-meta"><span class="pill ${escapeHtml(n.category)}">${escapeHtml(n.category)}</span><span class="source">${escapeHtml(n.source || "Campus notice")}</span></div><h3>${escapeHtml(n.title)}</h3><p>${escapeHtml(n.summary)}</p></div><div style="display:flex;align-items:center">${deadline}<button class="delete-btn" title="Delete notice" data-delete="${n.id}">×</button></div></article>`;
  }).join("");
  list.querySelectorAll("[data-delete]").forEach(btn => btn.addEventListener("click", async () => {
    if (!confirm("Delete this notice?")) return;
    await fetch(`/api/notices/${btn.dataset.delete}`, {method:"DELETE"});
    await refresh();
  }));
}
async function refresh(){ await Promise.all([loadStats(),loadNotices()]); }
$("#search").addEventListener("input",()=>{clearTimeout(debounce);debounce=setTimeout(loadNotices,220)});
$("#category-filter").addEventListener("change",e=>{currentCategory=e.target.value;loadNotices()});
document.querySelectorAll(".nav-item").forEach(btn=>btn.addEventListener("click",()=>{
  document.querySelectorAll(".nav-item").forEach(x=>x.classList.remove("active"));
  btn.classList.add("active");
  currentView=btn.dataset.view || "all";
  currentCategory=btn.dataset.category || "All";
  $("#category-filter").value=currentCategory;
  $("#crumb").textContent=currentView==="upcoming"?"Upcoming deadlines":currentCategory==="All"?"All notices":currentCategory;
  $("#section-title").textContent=currentView==="upcoming"?"Upcoming deadlines":currentCategory==="All"?"Latest notices":currentCategory+" notices";
  loadNotices();
}));
$("#open-modal").addEventListener("click",()=>$("#modal").classList.add("open"));
$("#close-modal").addEventListener("click",()=>$("#modal").classList.remove("open"));
$("#modal").addEventListener("click",e=>{if(e.target===$("#modal"))$("#modal").classList.remove("open")});

const uploadInput = document.querySelector('input[name="file"]');
uploadInput.addEventListener("change", async () => {
  const file = uploadInput.files[0];
  if (!file) return;
  $("#form-error").textContent = "Extracting text from document…";
  const fd = new FormData();
  fd.append("file", file);
  try {
    const res = await fetch("/api/extract", {method:"POST", body:fd});
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Text extraction failed.");
    if (data.text) {
      $("#notice-body").value = data.text;
      const categorySelect = document.querySelector('select[name="category"]');
      if (categorySelect && data.suggested_category) categorySelect.value = data.suggested_category;
      const deadlineInput = document.querySelector('input[name="deadline"]');
      if (deadlineInput && data.suggested_deadline) deadlineInput.value = data.suggested_deadline;
      $("#form-error").textContent = "Text extracted. Review the title and details before saving.";
    } else {
      $("#form-error").textContent = "No selectable text found. Paste the notice text manually.";
    }
  } catch(err) {
    $("#form-error").textContent = err.message;
  }
});

$("#notice-form").addEventListener("submit",async e=>{
  e.preventDefault();
  const form=e.currentTarget, button=form.querySelector("button[type=submit]");
  button.disabled=true;button.textContent="Saving…";$("#form-error").textContent="";
  try{
    const res=await fetch("/api/notices",{method:"POST",body:new FormData(form)});
    const data=await res.json();
    if(!res.ok)throw new Error(data.detail || "Could not save notice.");
    form.reset();$("#modal").classList.remove("open");await refresh();
  }catch(err){$("#form-error").textContent=err.message}
  finally{button.disabled=false;button.innerHTML='Save notice <span>→</span>'}
});
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();$("#search").focus()}if(e.key==="Escape")$("#modal").classList.remove("open")});
refresh();
