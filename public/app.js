const menu=document.querySelector('.menu'),nav=document.querySelector('#main-nav');
menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Close navigation':'Open navigation');});
document.querySelectorAll('.site-header a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false');menu.setAttribute('aria-label','Open navigation');}));
let language='en';
const galleryItems=[
{file:'paneer-making',en:'The people behind the paneer',bn:'পনির তৈরির পিছনের মানুষ',group:'production',description:'The dairy team working with curds and whey.'},
{file:'milk-testing',en:'Milk-testing workspace',bn:'দুধ পরীক্ষার জায়গা',group:'testing',description:'Milk analyser, pH meter and sampling instruments.'},
{file:'pasteuriser',en:'Paneer milk pasteuriser',bn:'পনিরের দুধ পাস্তুরাইজার',group:'production',description:'The actual pasteurisation equipment at the dairy.'},
{file:'paneer-vats',en:'Paneer production vats',bn:'পনির উৎপাদনের ভ্যাট',group:'production',description:'Stainless-steel vats used in paneer production.'},
{file:'milk-storage',en:'Milk storage tank',bn:'দুধ সংরক্ষণের ট্যাঙ্ক',group:'production',description:'Storage equipment inside the dairy.'},
{file:'production-detail',en:'Separating curds and whey',bn:'ছানা ও জল আলাদা করা',group:'production',description:'A closer look at curds draining in cloth.'},
{file:'processing-line',en:'Inside the processing line',bn:'প্রক্রিয়াকরণের যন্ত্রপাতি',group:'production',description:'Pipes, pump and controls at the dairy.'},
{file:'ph-testing',en:'pH testing instruments',bn:'পিএইচ পরীক্ষার যন্ত্র',group:'testing',description:'The supplied photograph shows the pH-testing setup.'},
{file:'analyser-reading',en:'A milk analyser reading',bn:'দুধ পরীক্ষার যন্ত্রের রিডিং',group:'testing',description:'A reading captured in the supplied photo; it describes that reading only.'},
{file:'milk-analyser',en:'Milk analysis equipment',bn:'দুধ বিশ্লেষণের যন্ত্র',group:'testing',description:'A closer view of the dairy’s milk analyser.'},
{file:'milk-vat',en:'A view inside the vat',bn:'ভ্যাটের ভিতরের একটি দৃশ্য',group:'production',description:'A detail from the owner-supplied production photographs.'},
{file:'dairy-deliveries',en:'Outside our dairy',bn:'আমাদের প্রতিষ্ঠানের বাইরে',group:'dairy',description:'The real building, vehicles and milk containers.'},
{file:'dairy-exterior',en:'Our home in Uttar Srirampur',bn:'উত্তর শ্রীরামপুরে আমাদের প্রতিষ্ঠান',group:'dairy',description:'The Madan Mohan Dairy building and original signage.'}
];
let activeFilter='all',activePhoto=0,photoTrigger=null;
const gallery=document.querySelector('#gallery'),dialog=document.querySelector('#photo-dialog');
const categoryLabel=group=>language==='bn'?({production:'উৎপাদন',testing:'দুধ পরীক্ষা',dairy:'আমাদের প্রতিষ্ঠান'}[group]):({production:'Production',testing:'Milk testing',dairy:'Our place'}[group]);
function renderGallery(){
 gallery.replaceChildren();
 galleryItems.forEach((item,index)=>{
  if(activeFilter!=='all'&&item.group!==activeFilter)return;
  const button=document.createElement('button');button.type='button';button.className='gallery-card';
  const title=language==='bn'?item.bn:item.en;button.setAttribute('aria-label',(language==='bn'?'ছবি বড় করে দেখুন: ':'Enlarge photograph: ')+title);
  const frame=document.createElement('div');frame.className='gallery-image';
  const img=new Image();img.src='./assets/'+item.file+'.webp';img.alt=title;img.width=1536;img.height=864;img.loading='lazy';frame.append(img);
  const name=document.createElement('b');name.textContent=title;
  const small=document.createElement('small');small.textContent=categoryLabel(item.group)+(language==='bn'?' · ছবি বড় করে দেখুন':' · View photograph');
  button.append(frame,name,small);button.addEventListener('click',()=>{photoTrigger=button;activePhoto=index;showPhoto();dialog.showModal();});
  gallery.append(button);
 });
}
function showPhoto(){
 const item=galleryItems[activePhoto],title=language==='bn'?item.bn:item.en;
 document.querySelector('#photo-title').textContent=title;
 const img=document.querySelector('#large-photo');img.src='./assets/'+item.file+'.webp';img.alt=title;
 document.querySelector('#photo-caption').textContent=language==='bn'?'প্রতিষ্ঠানের দেওয়া আসল ছবি।':item.description;
}
document.querySelectorAll('.filter').forEach(button=>button.addEventListener('click',()=>{
 activeFilter=button.dataset.filter;
 document.querySelectorAll('.filter').forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',String(b===button));});renderGallery();
}));
function stepPhoto(direction){
 const eligible=galleryItems.map((item,i)=>({item,i})).filter(x=>activeFilter==='all'||x.item.group===activeFilter).map(x=>x.i);
 const position=eligible.indexOf(activePhoto);activePhoto=eligible[(position+direction+eligible.length)%eligible.length];showPhoto();
}
document.querySelector('#close-photo').addEventListener('click',()=>dialog.close());
document.querySelector('#previous-photo').addEventListener('click',()=>stepPhoto(-1));
document.querySelector('#next-photo').addEventListener('click',()=>stepPhoto(1));
dialog.addEventListener('click',event=>{if(event.target===dialog){const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}});
dialog.addEventListener('close',()=>photoTrigger?.focus());
dialog.addEventListener('keydown',event=>{if(event.key==='ArrowRight'){event.preventDefault();stepPhoto(1);}if(event.key==='ArrowLeft'){event.preventDefault();stepPhoto(-1);}});
document.querySelector('#language').addEventListener('click',event=>{
 language=language==='en'?'bn':'en';document.documentElement.lang=language;
 document.querySelectorAll('[data-en]').forEach(el=>el.innerHTML=el.dataset[language]);
 event.currentTarget.textContent=language==='en'?'বাংলা':'English';event.currentTarget.setAttribute('aria-label',language==='en'?'Switch to Bengali':'Switch to English');
 document.querySelector('#close-photo').textContent=language==='bn'?'বন্ধ করুন':'Close';
 document.querySelector('#previous-photo').textContent=language==='bn'?'আগের ছবি':'Previous';
 document.querySelector('#next-photo').textContent=language==='bn'?'পরের ছবি':'Next';
 renderGallery();if(dialog.open)showPhoto();
});
document.querySelectorAll('.enquire').forEach(button=>button.addEventListener('click',()=>{
 document.querySelector('[name=product]').value=button.dataset.product;document.querySelector('#contact').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});document.querySelector('[name=name]').focus({preventScroll:true});
}));
document.querySelector('#year').textContent=new Date().getFullYear();
document.querySelector('#enquiry-form').addEventListener('submit',async event=>{
 event.preventDefault();const form=event.target,status=document.querySelector('#form-status'),button=form.querySelector('[type=submit]');
 if(location.protocol==='file:'){status.className='error';status.textContent=language==='bn'?'বার্তা পাঠাতে চালু সার্ভার প্রয়োজন। ফোন বা ইমেলে যোগাযোগ করতে পারেন।':'To send an enquiry, open the running website. You can also call or email us.';return;}
 button.disabled=true;button.textContent=language==='bn'?'পাঠানো হচ্ছে…':'Sending…';status.textContent='';status.className='';
 try{
  const response=await fetch('/api/enquiries',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(form)))});
  let result;try{result=await response.json();}catch{throw new Error(language==='bn'?'এখন বার্তা পাঠানো যাচ্ছে না। ফোন বা ইমেলে যোগাযোগ করুন।':'Enquiries are unavailable at this address. Please call or email us.');}
  if(!response.ok)throw new Error(result.error||'Unable to save. Please try again.');
  status.className='success';status.textContent=(language==='bn'?'ধন্যবাদ। আপনার বার্তা পর্যালোচনার জন্য জমা হয়েছে। রেফারেন্স: ':'Thank you. Your enquiry is saved for our team to review. Reference: ')+result.reference;form.reset();
 }catch(error){status.className='error';status.textContent=error.message==='Failed to fetch'?(language==='bn'?'সংযোগ পাওয়া যাচ্ছে না। পরে আবার চেষ্টা করুন।':'Connection unavailable. Please try again, or contact us by phone or email.'):error.message;
 }finally{button.disabled=false;button.textContent=language==='bn'?'আপনার বার্তা পাঠান':'Send your enquiry';}
});
renderGallery();
