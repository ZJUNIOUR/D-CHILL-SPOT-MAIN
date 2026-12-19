const $ = selector => document.querySelector(selector)
const root = document.documentElement
const theme = $('#theme')
const search = $('input')
const category = $('select')
const results = $('#results')
const pictures = {CHICKEN:'chicken', BEEF:'beef', Fish:'fish', BEVERAGES:'beverages'}
const label = name => name === name.toUpperCase() ? name[0]+name.slice(1).toLowerCase() : name
const money = price => '$'+price.toFixed(2)
const normalize = text => text.toLowerCase().trim().replace(/\s+/g,' ')
let menu

function append(parent, tag, text, cls) {
  const node = document.createElement(tag)
  if (text) node.textContent = text
  if (cls) node.className = cls
  parent.append(node)
  return node
}

theme.setAttribute('aria-pressed',root.dataset.theme === 'dark')
theme.onclick = () => {
  const dark = root.dataset.theme !== 'dark'
  root.dataset.theme = dark ? 'dark' : 'light'
  theme.setAttribute('aria-pressed',dark)
  try { localStorage.theme = root.dataset.theme } catch {}
}

for (const [name, file] of Object.entries(pictures)) {
  const link = append($('#photos'),'a',label(name))
  link.href = '#menu/'+name
  const image = append(link,'img')
  image.alt = ''
  image.src = 'images/'+file+'.jpg'
  append(link,'span','','arrow')
}

function renderItem(section, item) {
  const card = append(section,'article')
  const photo = menuPhotos[item.name]
  if (photo) {
    const image = append(card,'img','','dish-photo')
    image.alt = ''
    image.loading = 'lazy'
    image.decoding = 'async'
    image.onerror = () => image.remove()
    image.src = 'images/menu/'+photo
  }
  const info = append(card,'div','','dish-info')
  const heading = append(info,'div','','row')
  append(heading,'h3',item.name)
  if (item.price) append(heading,'strong',money(item.price))
  if (item.description) append(info,'p',item.description)
  for (const [size,price] of Object.entries(item.sizes || {})) {
    const row = append(info,'div','','row')
    append(row,'span',size)
    append(row,'strong',money(price))
  }
  if (item.availability) append(info,'small',item.availability)
  if (!item.groups.length) return
  const details = append(card,'details')
  append(details,'summary','View options')
  for (const key of item.groups) {
    const {min,max,options} = menu.groups[key]
    const count = min ? ' · Choose '+min+(max > min ? '–'+max : !max ? ' or more' : '') : ' · Optional'
    const paragraph = append(details,'p')
    append(paragraph,'b',key+count)
    append(paragraph,'br')
    paragraph.append(Object.entries(options).map(([name,price]) =>
      name+(price ? ' (+'+money(price)+')' : '')).join(', '))
  }
}

function render() {
  if (!menu) return
  const query = normalize(search.value)
  const matches = menu.items.filter(item =>
    (!category.value || item.categories.includes(category.value)) &&
    normalize([item.name,item.description,...item.categories].join(' ')).includes(query))
  results.replaceChildren()
  $('#status').textContent = matches.length ?
    matches.length+(matches.length === 1 ? ' item' : ' items') :
    'No matches. Try another name or select all categories.'
  const seen = new Set()
  for (const name of category.value ? [category.value] : menu.categories) {
    const items = matches.filter(item => item.categories.includes(name) && (!query || !seen.has(item)))
    if (!items.length) continue
    const section = append(results,'section')
    append(section,'h2',label(name))
    for (const item of items) {
      renderItem(section,item)
      seen.add(item)
    }
  }
}

function route() {
  const [path, key] = location.hash.split('/')
  const active = path === '#menu'
  $('#landing').hidden = active
  $('#catalog').hidden = !active
  document.title = 'D Chill Spot • '+(active ? 'Menu' : 'Jamaican Cuisine')
  document.querySelectorAll('nav a').forEach(link => {
    if (link.hash === (active ? '#menu' : '#home')) link.setAttribute('aria-current','page')
    else link.removeAttribute('aria-current')
  })
  if (active) {
    search.value = ''
    category.value = menu?.categories.find(name => encodeURIComponent(name) === key) || ''
    render()
    $('#catalog h1').focus({preventScroll:true})
  }
  window.scrollTo({top:0,behavior:'instant'})
}

category.onchange = () => {
  history.replaceState(null,'','#menu'+(category.value ? '/'+encodeURIComponent(category.value) : ''))
  render()
  window.scrollTo({top:0,behavior:'instant'})
}
search.oninput = () => {
  render()
  window.scrollTo({top:0,behavior:'instant'})
}
window.onhashchange = route
$('nav a[href="#menu"]').onclick = () => {
  if (location.hash === '#menu') route()
}
route()
fetch('menu.json').then(response => response.json()).then(data => {
  menu = data
  for (const name of menu.categories) category.add(new Option(label(name),name))
  if (location.hash.startsWith('#menu')) route()
}).catch(() => {
  $('#status').textContent = 'The menu could not load. Please refresh the page.'
})

