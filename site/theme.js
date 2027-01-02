// Run before CSS loads so the first frame uses the saved theme.
let preference
try { preference = localStorage.theme } catch {}
document.documentElement.dataset.theme = preference === 'dark' || preference === 'light'
  ? preference
  : (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
