// icons are listed in config/icons.json and loaded by name
fetch('config/icons.json').then(r => r.json()).then(names => {
  for (const name of names) {
    const img = document.createElement('img');
    img.src = 'assets/icons/' + name + '.svg';
    document.getElementById('icons').appendChild(img);
  }
});
const theme = localStorage.getItem('theme') || 'light';
document.body.style.backgroundImage = `url(assets/themes/${theme}.png)`;   // themes: light, dark
