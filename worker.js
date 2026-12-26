import {admin, notification, retryNotifications} from './worker-admin.js';
const headers = {"Content-Type":"application/json", "Cache-Control":"no-store", "X-Content-Type-Options":"nosniff"};
const json = (data,status=200)=>new Response(JSON.stringify(data),{status,headers});
export default {
 async scheduled(controller, env, ctx) { ctx.waitUntil(retryNotifications(env)); },
 async fetch(request, env, ctx) {
  const url = new URL(request.url);
  if (!url.pathname.startsWith('/api/')) {
   const response = await env.ASSETS.fetch(request);
   const secured = new Response(response.body,response);
   secured.headers.set('X-Content-Type-Options','nosniff');
   secured.headers.set('X-Frame-Options','DENY');
   secured.headers.set('Referrer-Policy','strict-origin-when-cross-origin');
   return secured;
  }
  if(url.pathname.startsWith('/api/admin/')) return admin(request,env,ctx);
  if(url.pathname !== '/api/enquiries') return json({error:'Not found'},404);
  if(request.method !== 'POST') return json({error:'Method not allowed'},405);
  if(request.headers.get('Origin') && request.headers.get('Origin') !== url.origin) return json({error:'Request origin not allowed'},403);
  if(!request.headers.get('Content-Type')?.includes('application/json')) return json({error:'JSON required'},415);
  let data;
  try {
   const reader=request.body?.getReader(); if(!reader) return json({error:'Empty request'},400);
   let size=0;const chunks=[];
   while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>12000){await reader.cancel();return json({error:'Request too large'},413);}chunks.push(value);}
   const body=new Uint8Array(size);let offset=0;for(const chunk of chunks){body.set(chunk,offset);offset+=chunk.byteLength;}
   data=JSON.parse(new TextDecoder().decode(body));
  }catch{return json({error:'Invalid request'},400);}
  if(!data || typeof data!=='object' || Array.isArray(data)) return json({error:'Invalid request'},400);
  const keys=['name','phone','email','product','customer_type','message'];
  const f=Object.fromEntries(keys.map(k=>[k,typeof data[k]==='string'?data[k].trim():'']));
  if(data.website || f.name.length<2 || f.name.length>100 || f.phone.length<7 || f.phone.length>30 || f.message.length<10 || f.message.length>2000 || f.email.length>200 || (f.email&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email)) || !['Malai Paneer','Pure Ghee','Both products'].includes(f.product) || !['Home customer','Retailer','Distributor','Restaurant / caterer'].includes(f.customer_type)) return json({error:'Please check your name, phone, email and message (10–2000 characters).'},400);
  try {
   const result=await env.DB.prepare('INSERT INTO enquiries (name,phone,email,product,customer_type,message) VALUES (?,?,?,?,?,?)').bind(...keys.map(k=>f[k])).run();
   ctx?.waitUntil(notification(env,result.meta.last_row_id));
   return json({reference:'MM-'+String(result.meta.last_row_id).padStart(6,'0')},201);
  }catch{return json({error:'Unable to save right now. Please try again later.'},503);}
 }
};
