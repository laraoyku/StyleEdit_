let showAll = false
const el = id => document.getElementById(id)
const form = el('filters')
const panel = el('panel')
let data, state, tab = 'shop'

async function request(url, method='GET') {
    const response = await fetch(url, {method, cache:'no-store'})
    const result = await response.json()
    if (!response.ok) throw Error(result.detail || 'Please check your choices.')
    return result
}

async function refresh() {
    data = await request('/api/recommendations')
    state = data.profile
    for (const key of ['style','category','colour']) {
        const select = form.elements[key]
        const values = [...new Set(data.catalogue.map(p => p[key]))].sort()
        select.replaceChildren(new Option('Any',''), ...values.map(v => new Option(v,v)))
        select.value = state[key]
    }
    form.elements.budget.value = state.budget
    form.elements.deals.checked = state.deals
    render()
}

form.onsubmit = async event => {
    event.preventDefault()
    const params = new URLSearchParams(new FormData(form))
    params.set('deals',form.elements.deals.checked)
    await request('/api/preferences?' + params,'POST')
    tab = 'shop'
    await refresh()
}

function switchTab(name) {
    tab = name
    render()
}

function photo(p) {
    return `<img loading="lazy" src="${p.photo}" alt="${p.name}" onerror="this.replaceWith('Photo unavailable')">`
}

function price(p) {
    return '€'+p.cost + (Number(p.sale) ? ` <s>€${p.price}</s>` : '')
}

function actions(p) {
    const inside = state.cart.includes(p.id)
    const over = p.cost > state.budget-data.spent
    return `<div class="row"><button onclick="act('like',${p.id})">${state.likes.includes(p.id)?'Unsave':'Save'}</button>
    <button class="solid" onclick="act('${inside?'remove':'add'}',${p.id})" ${over&&!inside?'disabled':''}>${inside?'Remove':over?'Over budget':'+ Bag'}</button></div>`
}

function render() {
    el('saved').textContent = 'Saved ('+state.likes.length+')'
    el('bag').textContent = 'Bag ('+state.cart.length+')'
    el('balance').textContent = '€'+data.spent+' in bag  ·  €'+(state.budget-data.spent)+' left'
    if (state.reminder) el('balance').textContent += state.reminder<=data.today?'  ·  Review your bag today':'  ·  Review on '+state.reminder
    const saved = tab==='saved'
    el('heading').textContent = saved?'Saved pieces':'Picked for you'
    const items = saved ? state.likes.map(id=>data.catalogue[id]) : data.items
    el('info').textContent = items.length+' pieces · Demo prices · '+(saved?'All saved items shown':'Match measures similarity to your preferences')
    const visible = saved || showAll ? items : items.slice(0,4)
    el('more').hidden = saved || items.length <= 4
    el('more').textContent = showAll ? 'Show top four' : 'Show all '+items.length+' pieces'
    el('grid').innerHTML = visible.map(p=>`<article>
    <button class="photo" onclick="details(${p.id})">${photo(p)}${Number(p.sale)?'<b>−'+p.sale+'%</b>':''}</button>
    <div class="row"><small>${p.colour} · ${p.style}</small><small>${p.match==null?'':p.match+'% match'}</small></div>
    <button class="name" onclick="details(${p.id})">${p.name}</button>
    <div>${price(p)}</div>${actions(p)}</article>`).join('') || (saved?'Save a piece to see it here.':'Try a higher budget or another category.')
}

async function act(action,id=0,extra='') {
    await request('/api/action/'+action+'?i='+id+extra,'POST')
    panel.close()
    await refresh()
}

function modal(title,content) {
    panel.innerHTML = `<div class="row"><h2>${title}</h2><button onclick="panel.close()">Close</button></div>`+content
    panel.showModal()
}

async function details(id) {
    const p = data.catalogue[id]
    modal(p.name,photo(p)+`<p>${p.tags} · ${price(p)}</p><a href="${p.source}" target="_blank" rel="noreferrer">Original listing</a>`+actions(p))
    await request('/api/action/view?i='+id,'POST')
    await refresh()
}

function openHistory() {
    modal('Recently viewed',[...state.views].reverse().map(id=>`<p><button onclick="details(${id})">${data.catalogue[id].name}</button></p>`).join('') || 'No recent views.')
    panel.insertAdjacentHTML('beforeend',`<p><button onclick="act('clear')">Clear views and saved pieces</button></p>`)
}

function openBag() {
    modal('Your bag',state.cart.map(id=>`<p>${data.catalogue[id].name} · ${price(data.catalogue[id])} <button onclick="act('remove',${id})">Remove</button></p>`).join('') || 'Your bag is empty.')
    if (state.cart.length) panel.insertAdjacentHTML('beforeend',`<p>Total €${data.spent}</p><label>Review date<input type="date" id="day" min="${data.today}" value="${state.reminder}"></label>
    <button onclick="if(el('day').value) act('schedule',0,'&day='+el('day').value)">Set reminder</button>
    <button onclick="act('schedule')">Cancel reminder</button>`)
}

window.onunhandledrejection = event => alert(event.reason.message)
refresh()
