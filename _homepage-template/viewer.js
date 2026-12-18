const viewer = document.querySelector('dialog');
const photos = [...document.querySelectorAll('a.photo')];
let current = 0;
function showPhoto(index) {
  current = (index + photos.length) % photos.length;
  const source = photos[current];
  const image = viewer.querySelector('img');
  image.src = source.href;
  image.alt = source.querySelector('img').alt;
  viewer.querySelector('output').textContent =
    image.alt + '   ·   ' + (current + 1) + ' / ' + photos.length;
}
photos.forEach((photo, index) => photo.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  showPhoto(index);
  viewer.showModal();
}));
viewer.querySelector('.close').onclick = () => viewer.close();
viewer.querySelector('.prev').onclick = () => showPhoto(current - 1);
viewer.querySelector('.next').onclick = () => showPhoto(current + 1);
viewer.onkeydown = event => {
  if (event.key === 'ArrowLeft') showPhoto(current - 1);
  if (event.key === 'ArrowRight') showPhoto(current + 1);
};
viewer.onclick = event => {
  if (event.target === viewer) viewer.close();
};
