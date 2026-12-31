"use client"
import Reports from "./Reports"
import Monitor from "./Monitor"
import Workspace from "./Workspace"
import {useState,useEffect} from "react"

export type User={login:string,site:string,role:string,active?:boolean}
export async function api(path:string, body?:unknown, method=body?"POST":"GET"){
 const r=await fetch("/api/v1/"+path,{method,headers:{"Content-Type":"application/json","X-VaxGuard":"1"},body:JSON.stringify(body)})
 if(r.status===401&&path!=="sessions")window.dispatchEvent(new Event("signedout"))
 const data=await r.json()
 if(!r.ok)throw Error(data.detail||"Request failed")
 return data
}
const roles={SA:"Super administrator",FM:"Facility manager",CO:"Cold chain officer",TO:"Transport officer",MT:"Maintenance technician",QC:"Quality control officer"}
function Access({me,run}:{me:User,run:(fn:()=>Promise<void>)=>void}){
 const [list,set]=useState<User[]>([])
 async function load(){set(await api("users"))}
 useEffect(()=>{run(load)},[])
 return <section><h2>Staff access</h2><form onSubmit={e=>{
 e.preventDefault();const form=e.currentTarget;const data=Object.fromEntries(new FormData(form))
 run(async()=>{await api("users",data);form.reset();await load()})}}>
 <label>Username<input required name="login"/></label><label>Initial password<input type="password" required minLength={12} name="password"/></label>
 <label>Facility ID<input required name="site"/></label>
 <label>Role<select name="role" defaultValue="CO">{Object.entries(roles).map(([k,v])=><option value={k} key={k}>{v}</option>)}</select></label>
 <button>Create account</button></form>
 <table><thead><tr><th>Staff</th><th>Facility</th><th>Role</th><th>Access</th></tr></thead><tbody>
 {list.map(x=>{const change=(data:Partial<User>)=>run(async()=>{
 if(confirm("Change access and end existing sessions for "+x.login+"?")){await api("users/"+x.login,{role:x.role,site:x.site,active:!!x.active,...data},"PATCH");await load()}})
 return <tr key={x.login}><td>{x.login}</td><td>{x.site}</td><td><select aria-label={"Role for "+x.login} disabled={x.login===me.login} value={x.role} onChange={e=>change({role:e.target.value})}>{Object.entries(roles).map(([k,v])=><option value={k} key={k}>{v}</option>)}</select></td>
 <td>{x.login===me.login?"Current session":<button onClick={()=>change({active:!x.active})}>{x.active?"Disable":"Enable"}</button>}</td></tr>})}
 </tbody></table></section>
}

export default function Page(){
 const [me,set]=useState<User|null>(null),[error,fail]=useState(""),[page,go]=useState("Monitor")
 async function run(task:()=>Promise<void>){fail("");try{await task()}catch(e){fail((e as Error).message)}}
 useEffect(()=>{const clear=()=>{set(null);go("Monitor")};window.addEventListener("signedout",clear)
 api("sessions/current").then(set).catch(clear);return ()=>window.removeEventListener("signedout",clear)},[])
 return <><header><strong suppressHydrationWarning>{typeof location!=="undefined"&&location.port==="8010"?"DEMO · ":""}✚ VaxGuard <span>AI</span></strong>{me&&<>{me.login} · {me.role} · {me.site}
 <button onClick={()=>run(async()=>{await api("sessions/current",undefined,"DELETE");set(null)})}>Sign out</button></>}</header>
 <main>{error&&<div role="alert">{error}</div>}
 {!me?<section className="login"><small>COLD CHAIN OPERATIONS</small><h1>Staff sign in</h1>
 <form onSubmit={e=>{e.preventDefault();const body=Object.fromEntries(new FormData(e.currentTarget));run(async()=>set(await api("sessions",body)))}}>
 <label>Username<input name="login" autoComplete="username" required/></label>
 <label>Password<input name="password" type="password" autoComplete="current-password" required/></label>
 <button>Sign in</button></form></section>:<>
 <h1>Operations</h1>
 <nav>{[...[...[...[...[...[...[...(me.role==="SA"?["Access"]:[]),...("SA FM CO".split(" ").includes(me.role)?["Reports"]:[])],...("SA FM CO QC TO".split(" ").includes(me.role)?["Transport"]:[])],...("SA FM CO QC".split(" ").includes(me.role)?["Inventory"]:[])],...("SA FM CO MT QC".split(" ").includes(me.role)?["Incidents"]:[])],...("SA FM CO".split(" ").includes(me.role)?["Monitor"]:[])],...("SA".split(" ").includes(me.role)?["System"]:[])],...("SA FM CO".split(" ").includes(me.role)?["Registry"]:[])].map(p=><button className={page===p?"active":""} key={p} onClick={()=>go(p)}>{p}</button>)}</nav>
 {page==="Monitor"&&["SA","FM","CO"].includes(me.role)&&<Monitor/>}
 {page==="Reports"&&<Reports admin={me.role==="SA"} run={run}/>}
 {page!=="Reports"&&page!=="Monitor"&&page!=="Access"&&<Workspace key={page} page={page} run={run}/>}
 {page==="Access"&&me.role==="SA"&&<Access me={me} run={run}/>}
 </>}</main><footer>Academic demonstration · For training only</footer></>
}
