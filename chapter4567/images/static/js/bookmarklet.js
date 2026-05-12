const siteUrl = window.bookmarkletSiteUrl || 'https://127.0.0.1:8000/';
const styleUrl = siteUrl + 'static/css/bookmarklet.css';
const minWidth = 250;
const minHeight = 250;
const validExtensions = ['jpg', 'jpeg', 'png'];

var head = document.getElementsByTagName('head')[0];
var link = document.createElement('link');
link.rel = 'stylesheet';
link.type = 'text/css';
link.href = styleUrl + '?r=' + Math.floor(Math.random() * 9999999999999999);
head.appendChild(link);

var body = document.getElementsByTagName('body')[0];
var boxHtml = `
  <div id="bookmarklet">
    <a href="#" id="close">&times;</a>
    <h1>Select an image to bookmark:</h1>
    <div class="images"></div>
  </div>`;
body.insertAdjacentHTML('beforeEnd', boxHtml);

function hasValidExtension(src) {
  try {
    const path = new URL(src, window.location.href).pathname;
    const extension = path.split('.').pop().toLowerCase();
    return validExtensions.includes(extension);
  } catch (error) {
    return false;
  }
}

function bookmarkletLaunch() {
  const bookmarklet = document.getElementById('bookmarklet');
  const imagesFound = bookmarklet.querySelector('.images');

  imagesFound.innerHTML = '';
  bookmarklet.style.display = 'block';

  bookmarklet.querySelector('#close').addEventListener('click', function(e) {
    e.preventDefault();
    bookmarklet.style.display = 'none';
  });

  const images = document.querySelectorAll('img');
  images.forEach(image => {
    const imageSrc = image.currentSrc || image.src;
    if (
      hasValidExtension(imageSrc)
      && image.naturalWidth >= minWidth
      && image.naturalHeight >= minHeight
    ) {
      const imageFound = document.createElement('img');
      imageFound.src = imageSrc;
      imageFound.alt = image.alt || '';
      imagesFound.append(imageFound);
    }
  });

  imagesFound.querySelectorAll('img').forEach(image => {
    image.addEventListener('click', function(event) {
      const imageSelected = event.target;
      bookmarklet.style.display = 'none';
      window.open(
        siteUrl + 'images/create/?url='
        + encodeURIComponent(imageSelected.src)
        + '&title='
        + encodeURIComponent(document.title),
        '_blank'
      );
    });
  });
}

bookmarkletLaunch();
