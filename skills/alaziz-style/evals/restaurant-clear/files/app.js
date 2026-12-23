const skjema = document.getElementById('skjema'), svar = document.getElementById('svar');
skjema.addEventListener('submit', e => { e.preventDefault(); const d = new FormData(skjema); svar.textContent = `Takk, ${d.get('navn')}. Vi holder av bord til ${d.get('antall')} den ${d.get('dato')}.`; skjema.querySelector('button').disabled = true; });
