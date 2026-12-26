import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker.js';
const payload={name:'Test Customer',phone:'+919876543210',email:'test@example.com',product:'Malai Paneer',customer_type:'Retailer',message:'Please quote for a bulk order.'};
const req=(data,headers={})=>new Request('https://dairy.example/api/enquiries',{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(data)});
test('inserts parameters into D1 and returns reference',async()=>{let values;const env={DB:{prepare(sql){assert.match(sql,/VALUES \(\?,\?,\?,\?,\?,\?\)/);return{bind(...args){values=args;return{async run(){return{meta:{last_row_id:42}}}}}}}}};const response=await worker.fetch(req(payload),env);assert.equal(response.status,201);assert.equal((await response.json()).reference,'MM-000042');assert.equal(values[0],payload.name);});
test('rejects invalid input and external origin',async()=>{assert.equal((await worker.fetch(req({...payload,message:'x'}),{})).status,400);assert.equal((await worker.fetch(req(payload,{Origin:'https://evil.example'}),{})).status,403);assert.equal((await worker.fetch(req({message:'x'.repeat(13000)}),{})).status,413);});
test('database failures do not leak details',async()=>{const response=await worker.fetch(req(payload),{DB:{prepare(){throw new Error('private database details')}}});assert.equal(response.status,503);assert.ok(!(await response.text()).includes('private database'));});
