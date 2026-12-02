import {createContext,useContext,useEffect,useState} from "react";
import api from "../services/api";
const C=createContext(null);
export function AuthProvider({children}){
 const [user,setUser]=useState(()=>JSON.parse(localStorage.getItem("arth_user")||"null"));
 const [loading,setLoading]=useState(true);
 useEffect(()=>{const t=localStorage.getItem("arth_token"); if(!t){setLoading(false);return;} api.get("/auth/me").then(r=>setUser(r.data.data)).catch(()=>{localStorage.removeItem("arth_token");localStorage.removeItem("arth_user");setUser(null)}).finally(()=>setLoading(false))},[]);
 const login=async(email,password)=>{const r=await api.post("/auth/login",{email,password}); localStorage.setItem("arth_token",r.data.data.access_token); localStorage.setItem("arth_user",JSON.stringify(r.data.data.user)); setUser(r.data.data.user);};
 const register=async(name,email,password)=>api.post("/auth/register",{name,email,password});
 const logout=()=>{localStorage.removeItem("arth_token");localStorage.removeItem("arth_user");setUser(null);};
 return <C.Provider value={{user,loading,login,register,logout}}>{children}</C.Provider>
}
export const useAuth=()=>useContext(C);
