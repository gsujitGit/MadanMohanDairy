// The owner supplies this original asset. Never replace it with a reconstructed logo.
document.querySelectorAll('.brand').forEach(brand=>{const logo=new Image();logo.alt='Madan Mohan Dairy Farm — Malai Paneer & Pure Ghee';logo.className='approved-logo';logo.width=165;logo.height=110;logo.onload=()=>{brand.replaceChildren(logo);};logo.src='./assets/approved-logo.jpg';});
