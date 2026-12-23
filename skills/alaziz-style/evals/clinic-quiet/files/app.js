const valgt = document.getElementById('valgt'), bekreft = document.getElementById('bekreft'), timer = [...document.querySelectorAll('#timer button')];
timer.forEach(t => t.addEventListener('click', () => { timer.forEach(x => x.classList.toggle('valgt', x === t)); valgt.textContent = `Du har valgt klokken ${t.textContent}.`; bekreft.disabled = false; }));
bekreft.addEventListener('click', () => { valgt.textContent = valgt.textContent.replace('Du har valgt', 'Bekreftet:'); bekreft.disabled = true; });
