// Fechas de los estudios. Si algo cambia, se toca aquí.
function fechas(l, hoy) {
  const es = l === 'es', ya = f => hoy >= new Date(f + 'T00:00');
  const semestre = 4 + ['2027-01-31', '2027-09-15', '2028-01-31', '2028-09-15'].filter(ya).length; // inicio del 5.º al 8.º
  const ord = es ? ['cuarto', 'quinto', 'sexto', 'séptimo', 'octavo'] : ['fourth', 'fifth', 'sixth', 'seventh', 'eighth'];
  const daw = ya('2027-06-01'); // Zonzamas terminado
  return {
    // ponytail: tras el 8.º semestre se calla; el título del grado se añade a mano
    uoc: ya('2029-01-31') ? '' : es ? `Estoy en el ${ord[semestre - 4]} semestre.` : `I’m in my ${ord[semestre - 4]} semester.`,
    daw: daw ? (es ? 'Lo terminé en mayo de 2027.' : 'I finished it in May 2027.') : es ? 'Estoy en el segundo y último curso.' : 'I’m in the second and final year.',
    dawAnos: daw ? (es ? 'De 2025 a 2027' : '2025 to 2027') : es ? 'Desde 2025' : 'Since 2025',
    estudios: daw ? (es ? 'A la vez estudio Ciencia de Datos en la UOC, y en 2027 terminé Desarrollo de Aplicaciones Web en el CIFP Zonzamas.' : 'I’m also studying Data Science at UOC, and in 2027 I finished Web Application Development at CIFP Zonzamas.')
      : es ? 'A la vez estudio Ciencia de Datos en la UOC y Desarrollo de Aplicaciones Web en el CIFP Zonzamas.' : 'I’m also studying Data Science at UOC and Web Application Development at CIFP Zonzamas.',
    actualizado: new Date(document.lastModified).toLocaleDateString(es ? 'es-ES' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' }),
  };
}

const textos = fechas(document.documentElement.lang, new Date());
for (const el of document.querySelectorAll('[data-fecha]')) {
  el.textContent = textos[el.dataset.fecha];
  el.closest('[hidden]')?.removeAttribute('hidden');
}

for (const a of document.querySelectorAll('[data-lang]')) {
  a.addEventListener('click', () => {
    try { localStorage.setItem('portfolio-language', a.dataset.lang); } catch { /* sin almacenamiento, el enlace funciona igual */ }
  });
}
