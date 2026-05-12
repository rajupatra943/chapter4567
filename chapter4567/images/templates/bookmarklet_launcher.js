(function() {
  const siteUrl = '{{ request.scheme|escapejs }}://{{ request.get_host|escapejs }}/';
  window.bookmarkletSiteUrl = siteUrl;

  if (!window.bookmarklet) {
    const bookmarkletJs = document.body.appendChild(document.createElement('script'));
    bookmarkletJs.src = siteUrl + 'static/js/bookmarklet.js?r=' + Math.floor(Math.random() * 9999999999999999);
    window.bookmarklet = true;
  } else {
    bookmarkletLaunch();
  }
})();
