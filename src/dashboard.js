import {initializeApp} from 'firebase/app';
import {getAuth,GoogleAuthProvider,signInWithPopup,signOut,onAuthStateChanged} from 'firebase/auth';
import {getFirestore,collection,doc,addDoc,setDoc,onSnapshot,query,limit,orderBy,serverTimestamp} from 'firebase/firestore';
const $=id=>document.getElementById(id);
const status=$('status');
const key=import.meta.env.VITE_FIREBASE_API_KEY;
const owner=import.meta.env.VITE_COLIN_OWNER_UID;
if(!key||!owner){status.textContent='Setup required: configure Firebase API key and owner UID.'; $('login').disabled=true;}
else {
const app=initializeApp({apiKey:key,authDomain:'colin-a.firebaseapp.com',projectId:'colin-a',appId:'1:845827583823:web:aeeff061825b3978365f3a'});
const auth=getAuth(app), db=getFirestore(app);
let uid=null, subscriptions=[];
const col=name=>collection(db,'users',uid,name);
const report=e=>{status.textContent=e.message||String(e)};
$('login').onclick=async()=>{try{if(auth.currentUser)await signOut(auth);else await signInWithPopup(auth,new GoogleAuthProvider());}catch(e){report(e)}};
function watch(name,target,format,sorted=false){
const source=sorted?query(col(name),orderBy('created','desc'),limit(50)):query(col(name),limit(50));
subscriptions.push(onSnapshot(source,snap=>{const nodes=snap.docs.map(d=>{const a=document.createElement('article');a.textContent=format(d.data(),d.id);return a});$(target).replaceChildren(...nodes)},report));
}
onAuthStateChanged(auth,user=>{
subscriptions.forEach(fn=>fn());subscriptions=[];uid=null;
for(const id of ['tasks','projects','memories'])$(id).replaceChildren();
$('login').textContent=user?'Sign out':'Sign in with Google';
$('workspace').hidden=true;
if(!user){status.textContent='Sign in to continue.';return}
if(user.uid!==owner){status.textContent='This account is not the configured owner.';return}
uid=user.uid;$('workspace').hidden=false;status.textContent='Signed in as '+(user.email||'owner');
watch('tasks','tasks',d=>d.status+' · '+d.prompt+'\n'+(d.result||''),true);
watch('projects','projects',d=>d.name+'\n'+d.notes);
watch('memory','memories',(d,id)=>id+'\n'+d.value);
});
function submit(id,fn){$(id).onsubmit=async e=>{e.preventDefault();if(!uid)return;const b=e.target.querySelector('button');b.disabled=true;try{await fn();e.target.reset()}catch(err){report(err)}finally{b.disabled=false}}}
submit('task',()=>addDoc(col('tasks'),{kind:'draft',prompt:$('prompt').value,status:'queued',created:serverTimestamp()}));
submit('project',()=>addDoc(col('projects'),{name:$('projectName').value,notes:$('projectNotes').value}));
submit('memory',()=>{const name=$('key').value.trim();if(!name||name.includes('/')||name==='.'||name==='..')throw Error('Invalid memory name');return setDoc(doc(col('memory'),name),{value:$('value').value})});
}
