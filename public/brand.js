// The owner supplies this original asset. Never replace it with a reconstructed logo.
document.querySelectorAll('.brand').forEach(brand=>{const logo=new Image();logo.alt='Madan Mohan Dairy Farm';logo.className='approved-logo';logo.onload=()=>{brand.replaceChildren(logo);};logo.src='./assets/approved-logo.png';});
