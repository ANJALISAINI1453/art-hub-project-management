import {useEffect,useState} from "react"; import {Link,useNavigate,useParams} from "react-router-dom"; import api from "../services/api"; import Modal from "../components/Modal"; import Toast from "../components/Toast";
const statuses=["Todo","In Progress","Completed"], priorities=["Low","Medium","High"];
export default function ProjectDetails(){const {id}=useParams();const nav=useNavigate();const [p,setP]=useState(null);const [tasks,setTasks]=useState([]);const [members,setMembers]=useState([]);const [open,setOpen]=useState(false);const [memberOpen,setMemberOpen]=useState(false);const [form,setForm]=useState({title:"",description:"",priority:"Medium",assignee_id:"",due_date:""});const [email,setEmail]=useState("");const [filters,setFilters]=useState({search:"",status:"",priority:""});const [toast,setToast]=useState("");const [error,setError]=useState("");

const load = () => {
  const params = { limit: 50 };

  if (filters.search.trim()) {
    params.search = filters.search.trim();
  }

  if (filters.status) {
    params.status = filters.status;
  }

  if (filters.priority) {
    params.priority = filters.priority;
  }

  Promise.all([
    api.get(`/projects/${id}`),
    api.get(`/projects/${id}/tasks`, { params }),
    api.get(`/projects/${id}/members`)
  ])
    .then(([a, b, c]) => {
      setP(a.data.data);
      setTasks(b.data.data.tasks);
      setMembers(c.data.data);
      setError("");
    })
    .catch(e => {
      console.error("Project loading error:", e.response?.data);
      setError(
        e.response?.data?.detail?.toString() ||
        "Could not load project"
      );
    });
};

useEffect(()=>{load()},[id,filters.search,filters.status,filters.priority]);
async function createTask(e){e.preventDefault();try{await api.post(`/projects/${id}/tasks`,{...form,assignee_id:form.assignee_id?Number(form.assignee_id):null,due_date:form.due_date?new Date(form.due_date).toISOString():null});setOpen(false);setForm({title:"",description:"",priority:"Medium",assignee_id:"",due_date:""});setToast("Task created");load()}catch(e){setError(e.response?.data?.detail||"Could not create task")}}
async function addMember(e){e.preventDefault();try{await api.post(`/projects/${id}/members`,{email});setEmail("");setMemberOpen(false);setToast("Member added");load()}catch(e){setError(e.response?.data?.detail||"Could not add member")}}
async function updateStatus(t,status){try{await api.patch(`/tasks/${t.id}`,{status});setToast("Task updated");load()}catch(e){setError(e.response?.data?.detail||"Could not update task")}}
async function deleteProject(){if(!confirm("Delete this project?"))return;try{await api.delete(`/projects/${id}`);nav("/projects")}catch(e){setError(e.response?.data?.detail||"Could not delete project")}}
if(!p)return <div className="center"><div className="spinner"/></div>;
return <div><header className="top"><div><Link to="/projects" className="back">← Projects</Link><h1>{p.name}</h1><p className="muted">{p.description||"No description."}</p></div><div className="actions"><button className="ghost" onClick={()=>setMemberOpen(true)}>＋ Member</button><button className="primary" onClick={()=>setOpen(true)}>＋ Task</button></div></header>{error&&<div className="alert">{error}</div>}<div className="detail-layout"><section className="panel"><div className="section-head"><div><h2>Tasks</h2><p className="muted">{tasks.length} visible tasks</p></div></div><div className="filters"><input placeholder="Search tasks…" value={filters.search} onChange={e=>setFilters({...filters,search:e.target.value})}/><select value={filters.status} onChange={e=>setFilters({...filters,status:e.target.value})}><option value="">All status</option>{statuses.map(s=><option key={s}>{s}</option>)}</select><select value={filters.priority} onChange={e=>setFilters({...filters,priority:e.target.value})}><option value="">All priority</option>{priorities.map(s=><option key={s}>{s}</option>)}</select></div>{tasks.length?<div className="task-list">{tasks.map(t=><div className="task-row" key={t.id}><div className="task-main"><Link to={`/tasks/${t.id}`}><h3>{t.title}</h3></Link><p>{t.description}</p><div className="tags"><span className={`priority ${t.priority.toLowerCase()}`}>{t.priority}</span><span className={`status ${t.status.toLowerCase().replaceAll(" ","-")}`}>{t.status}</span></div></div><div className="task-side"><select value={t.status} onChange={e=>updateStatus(t,e.target.value)}><option>Todo</option><option>In Progress</option><option>Completed</option></select><small>Assignee: {t.assignee_id?`#${t.assignee_id}`:"Unassigned"}</small></div></div>)}</div>:<div className="empty compact"><div>✓</div><h3>No matching tasks</h3><p>Try changing your filters or create a new task.</p></div>}</section><aside className="panel side-panel"><h2>Members</h2><p className="muted">{members.length} people in this project</p>{members.map(m=><div className="member" key={m.user_id}><div className="avatar small">{m.name[0]}</div><div><b>{m.name}</b><small>{m.email}</small></div>{m.user_id===p.owner_id&&<span className="owner">Owner</span>}</div>)}<hr/><div className="project-meta"><span>Project ID</span><b>#{p.id}</b></div><div className="project-meta"><span>Owner</span><b>#{p.owner_id}</b></div><button className="danger-outline" onClick={deleteProject}>Delete project</button></aside></div>{open&&<Modal title="Create task" onClose={()=>setOpen(false)}><form onSubmit={createTask}><label>Title<input required value={form.title} onChange={e=>setForm({...form,title:e.target.value})} placeholder="Task title"/></label><label>Description<textarea required value={form.description} onChange={e=>setForm({...form,description:e.target.value})} placeholder="Describe the work"/></label><div className="two"><label>Priority<select value={form.priority} onChange={e=>setForm({...form,priority:e.target.value})}>{priorities.map(x=><option key={x}>{x}</option>)}</select></label><label>Due date<input type="date" value={form.due_date} onChange={e=>setForm({...form,due_date:e.target.value})}/></label></div><label>Assignee<select value={form.assignee_id} onChange={e=>setForm({...form,assignee_id:e.target.value})}><option value="">Unassigned</option>{members.map(m=><option key={m.user_id} value={m.user_id}>{m.name}</option>)}</select></label><button className="primary full">Create task</button></form></Modal>}{memberOpen&&<Modal title="Add project member" onClose={()=>setMemberOpen(false)}><form onSubmit={addMember}><label>Registered user email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="member@example.com"/></label><button className="primary full">Add member</button></form></Modal>}<Toast message={toast} onClose={()=>setToast("")}/></div>}
