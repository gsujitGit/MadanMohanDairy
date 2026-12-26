const encoder=new TextEncoder();
const hex=bytes=>Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('');
const random=()=>hex(crypto.getRandomValues(new Uint8Array(32)));
const hash=async text=>hex(await crypto.subtle.digest('SHA-256',encoder.encode(text)));
const json=(data,status=200,cookie)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...(cookie?{'Set-Cookie':cookie}:{})}});
export async function notification(env,id){
 if(!env.RESEND_API_KEY||!env.MAIL_FROM)return;
 const reference='MM-'+String(id).padStart(6,'0');
 try{
  const response=await fetch('https://api.resend.com/emails',{method:'POST',headers:{Authorization:'Bearer '+env.RESEND_API_KEY,'Content-Type':'application/json','Idempotency-Key':'dairy-enquiry/'+id},body:JSON.stringify({from:env.MAIL_FROM,to:[env.ADMIN_EMAIL||'madanmohandairy@gmail.com'],subject:'New dairy enquiry '+reference,text:'A new enquiry '+reference+' is awaiting review. Sign in to your Madan Mohan Dairy admin dashboard to view and approve it. Approval requires administrator login.'}),signal:AbortSignal.timeout(12000)});
  if(!response.ok)throw new Error('Provider rejected request');
  const result=await response.json();
  await env.DB.prepare("UPDATE email_outbox SET state='sent',provider_id=?,attempts=attempts+1,last_attempt_at=CURRENT_TIMESTAMP WHERE enquiry_id=?").bind(result.id||'',id).run();
 }catch{await env.DB.prepare('UPDATE email_outbox SET attempts=attempts+1,last_attempt_at=CURRENT_TIMESTAMP WHERE enquiry_id=?').bind(id).run();}
}
export async function retryNotifications(env){const jobs=await env.DB.prepare("SELECT enquiry_id FROM email_outbox WHERE state='queued' ORDER BY id LIMIT 20").all();for(const job of jobs.results)await notification(env,job.enquiry_id);}
function cookieToken(request){return request.headers.get('Cookie')?.match(/(?:^|;\s*)dairy_admin=([a-f0-9]{64})(?:;|$)/)?.[1]||'';}
async function session(request,env){const token=cookieToken(request);if(!token)return null;return env.DB.prepare('SELECT email,csrf FROM admin_sessions WHERE token_hash=? AND expires_at>?').bind(await hash(token),Math.floor(Date.now()/1000)).first();}
async function readBody(request){const reader=request.body?.getReader();if(!reader)throw new Error('Invalid request');const chunks=[];let size=0;while(true){const{done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>12000){await reader.cancel();throw new Error('Request too large');}chunks.push(value);}const bytes=new Uint8Array(size);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength;}const data=JSON.parse(new TextDecoder().decode(bytes));if(!data||typeof data!=='object'||Array.isArray(data))throw new Error('Invalid request');return data;}
export async function admin(request,env,ctx){
 const url=new URL(request.url),path=url.pathname;
 if(!['GET','POST'].includes(request.method))return json({error:'Method not allowed'},405);
 if(request.method==='POST'&&request.headers.get('Origin')&&request.headers.get('Origin')!==url.origin)return json({error:'Origin not allowed'},403);
 const secure='; HttpOnly; Secure; SameSite=Strict; Path=/api/admin';
 try{
  if(path==='/api/admin/login'&&request.method==='POST'){
   if(!env.ADMIN_SALT||!env.ADMIN_PASSWORD_HASH||!env.ADMIN_EMAIL)return json({error:'Administrator setup is required on the server.'},503);
   const data=await readBody(request);
   if(typeof data.password!=='string'||typeof data.email!=='string'||data.password.length>500)return json({error:'Invalid credentials'},400);
   const now=Math.floor(Date.now()/1000),client=await hash(request.headers.get('CF-Connecting-IP')||'unknown');
   await env.DB.prepare('DELETE FROM login_attempts WHERE created_at<?').bind(now-900).run();
   const count=await env.DB.prepare('SELECT COUNT(*) AS n FROM login_attempts WHERE client_key=?').bind(client).first();
   if(count.n>=5)return json({error:'Too many attempts. Try again in 15 minutes.'},429);
   await env.DB.prepare('INSERT INTO login_attempts(client_key,created_at) VALUES (?,?)').bind(client,now).run();
   if(!/^[a-f0-9]{32}$/.test(env.ADMIN_SALT)||!/^[a-f0-9]{64}$/.test(env.ADMIN_PASSWORD_HASH))return json({error:'Administrator configuration is invalid.'},503);
   const key=await crypto.subtle.importKey('raw',encoder.encode(data.password),'PBKDF2',false,['deriveBits']);
   const salt=new Uint8Array(env.ADMIN_SALT.match(/../g).map(n=>parseInt(n,16)));
   const derived=new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',salt,iterations:100000,hash:'SHA-256'},key,256));
   const expected=new Uint8Array(env.ADMIN_PASSWORD_HASH.match(/../g).map(n=>parseInt(n,16)));
   let mismatch=0;for(let i=0;i<32;i++)mismatch|=derived[i]^expected[i];
   if(mismatch!==0||data.email.toLowerCase()!==env.ADMIN_EMAIL.toLowerCase())return json({error:'Incorrect email or password.'},401);
   const token=random(),csrf=random();
   await env.DB.batch([env.DB.prepare('DELETE FROM admin_sessions WHERE expires_at<?').bind(now),env.DB.prepare('INSERT INTO admin_sessions(token_hash,email,csrf,expires_at) VALUES (?,?,?,?)').bind(await hash(token),env.ADMIN_EMAIL,csrf,now+28800),env.DB.prepare('DELETE FROM login_attempts WHERE client_key=?').bind(client)]);
   return json({email:env.ADMIN_EMAIL,csrf},200,'dairy_admin='+token+secure+'; Max-Age=28800');
  }
  const user=await session(request,env);
  if(!user)return json({error:'Please sign in.'},401);
  if(path==='/api/admin/session'&&request.method==='GET')return json(user);
  if(path==='/api/admin/enquiries'&&request.method==='GET'){
   const page=Math.max(1,Number(url.searchParams.get('page')||1));if(!Number.isSafeInteger(page))return json({error:'Invalid page'},400);
   const status=url.searchParams.get('status'),filtered=['pending','approved'].includes(status);
   const sql="SELECT e.*,COALESCE(o.state,'not queued') AS email_status FROM enquiries e LEFT JOIN email_outbox o ON o.enquiry_id=e.id"+(filtered?' WHERE e.status=?':'')+' ORDER BY e.id DESC LIMIT 25 OFFSET ?';
   const rows=await env.DB.prepare(sql).bind(...(filtered?[status]:[]),(page-1)*25).all();
   const counts=await env.DB.prepare('SELECT status,COUNT(*) AS n FROM enquiries GROUP BY status').all();
   return json({rows:rows.results,counts:Object.fromEntries(counts.results.map(r=>[r.status,r.n])),page,email_configured:!!(env.RESEND_API_KEY&&env.MAIL_FROM)});
  }
  if(request.method!=='POST')return json({error:'Not found'},404);
  if(request.headers.get('X-CSRF-Token')!==user.csrf)return json({error:'Session verification failed. Reload and sign in again.'},403);
  const data=await readBody(request);
  if(path==='/api/admin/logout'){await env.DB.prepare('DELETE FROM admin_sessions WHERE token_hash=?').bind(await hash(cookieToken(request))).run();return json({ok:true},200,'dairy_admin='+secure+'; Max-Age=0');}
  if(path==='/api/admin/retry-emails'){ctx.waitUntil(retryNotifications(env));return json({ok:true});}
  if(path==='/api/admin/approve'){
   if(!Number.isSafeInteger(data.id)||data.id<1)return json({error:'Invalid enquiry'},400);
   const result=await env.DB.prepare("UPDATE enquiries SET status='approved',approved_at=CURRENT_TIMESTAMP,approved_by=? WHERE id=? AND status='pending'").bind(user.email,data.id).run();
   if(result.meta.changes!==1)return json({error:'Enquiry does not exist or is already approved.'},409);
   return json({ok:true});
  }
  return json({error:'Not found'},404);
 }catch{return json({error:'Unable to complete request. Check server configuration and try again.'},503);}
}
