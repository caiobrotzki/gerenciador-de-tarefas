'use strict';
const CHAVE = 'planejador-estudos:v1';
const $ = id => document.getElementById(id);
let tarefas = [], edicao = null, bloqueado = false;
const dataLocal = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
function avisar(texto, erro = false) { $('aviso').textContent = texto; $('aviso').className = erro ? 'erro' : ''; }
function validar(lista) {
  if (!Array.isArray(lista) || lista.length > 10000) throw Error('Lista de tarefas inválida.');
  const ids = new Set();
  return lista.map(t => {
    if (!t || typeof t.id !== 'string' || !t.id || t.id.length > 100 || ids.has(t.id) ||
        typeof t.titulo !== 'string' || !t.titulo.trim() || t.titulo.length > 120 ||
        typeof t.materia !== 'string' || !t.materia.trim() || t.materia.length > 80 ||
        typeof t.dia !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(t.dia) ||
        Number.isNaN(Date.parse(t.dia)) || new Date(t.dia).toISOString().slice(0,10) !== t.dia ||
        !Number.isInteger(t.minutos) || t.minutos < 1 || t.minutos > 1440 || typeof t.concluida !== 'boolean')
      throw Error('Uma tarefa contém dados inválidos. Nenhum dado foi substituído.');
    ids.add(t.id);
    return {id:t.id, titulo:t.titulo, materia:t.materia, dia:t.dia, minutos:t.minutos, concluida:t.concluida};
  });
}
function ler() {
  try {
    const bruto = localStorage.getItem(CHAVE);
    const dados = bruto === null ? {versao:1,tarefas:[]} : JSON.parse(bruto);
    if (dados.versao !== 1) throw Error('Versão de dados desconhecida.');
    tarefas = validar(dados.tarefas); bloqueado = false;
  } catch (_) {
    bloqueado = true;
    avisar('Não foi possível ler a agenda. Os dados existentes não serão sobrescritos. Verifique as permissões de armazenamento do navegador.', true);
  }
}
function salvar(proximas) {
  if (bloqueado) { avisar('Armazenamento indisponível ou dados inválidos. Não foi possível salvar.', true); return false; }
  try {
    proximas = validar(proximas);
    localStorage.setItem(CHAVE, JSON.stringify({versao:1,tarefas:proximas}));
    tarefas = proximas; renderizar(); avisar('Salvo neste navegador.'); return true;
  } catch (_) { avisar('Não foi possível salvar. O armazenamento pode estar cheio ou bloqueado. Exporte um backup.', true); return false; }
}
function elemento(tag, texto, classe) { const e = document.createElement(tag); e.textContent = texto; if (classe) e.className = classe; return e; }
function duracao(n) { return n >= 60 ? `${Math.floor(n/60)} h ${String(n%60).padStart(2,'0')} min` : `${n} min`; }
function renderizar() {
  const hoje = new Date(), segunda = new Date(hoje), domingo = new Date(hoje);
  segunda.setDate(hoje.getDate() - (hoje.getDay()+6)%7);
  domingo.setTime(segunda.getTime()); domingo.setDate(segunda.getDate()+6);
  const periodo = $('periodo').value, status = $('status').value;
  const periodoTarefas = tarefas.filter(t => periodo === 'todas' || (periodo === 'hoje' ? t.dia === dataLocal(hoje) : t.dia >= dataLocal(segunda) && t.dia <= dataLocal(domingo)));
  const prontas = periodoTarefas.filter(t => t.concluida);
  $('total').textContent = periodoTarefas.length;
  $('concluidas').textContent = `${prontas.length} · ${periodoTarefas.length ? Math.round(100*prontas.length/periodoTarefas.length) : 0}%`;
  $('tempo').textContent = duracao(prontas.reduce((n,t) => n+t.minutos,0));
  $('lista').replaceChildren();
  const visiveis = periodoTarefas.filter(t => status === 'todas' || (status === 'concluidas' ? t.concluida : !t.concluida)).sort((a,b) => a.dia.localeCompare(b.dia) || Number(a.concluida)-Number(b.concluida));
  for (const t of visiveis) {
    const artigo = elemento('article','','tarefa'), info = elemento('div',''), acoes = elemento('div','','acoes');
    info.append(elemento('div',t.materia,'materia'),elemento('h3',t.titulo),elemento('div',`${t.dia.split('-').reverse().join('/')} · ${duracao(t.minutos)}`,'meta'));
    function botao(texto, acao, classe='contorno') { const b=elemento('button',texto,classe); b.onclick=acao; acoes.append(b); }
    botao(t.concluida ? 'Reabrir' : 'Concluir', () => { ler(); salvar(tarefas.map(x=>x.id===t.id ? {...x,concluida:!x.concluida}:x)); });
    botao('Editar', () => abrir(t));
    botao('Excluir', () => { if(confirm(`Excluir “${t.titulo}”?`)) { ler(); salvar(tarefas.filter(x=>x.id!==t.id)); } }, 'perigo');
    artigo.append(info,elemento('span',t.concluida?'Concluída':'Pendente',`status ${t.concluida?'pronta':''}`),acoes); $('lista').append(artigo);
  }
  if (!visiveis.length) $('lista').append(elemento('p','Nenhuma tarefa neste filtro.','vazio'));
}
function abrir(t=null) {
  edicao = t?.id ?? null; $('formulario').reset(); $('editor').hidden=false;
  $('titulo-editor').textContent=t?'Editar tarefa':'Nova tarefa';
  for (const campo of ['titulo','materia','dia','minutos']) $('formulario').elements[campo].value=t?.[campo] ?? (campo==='dia'?dataLocal(new Date()):campo==='minutos'?60:'');
  $('formulario').elements.titulo.focus();
}
$('nova').onclick=()=>abrir();
$('cancelar').onclick=()=>{$('editor').hidden=true; edicao=null;};
$('formulario').onsubmit=e=>{
  e.preventDefault(); ler(); if(bloqueado) return;
  const anterior=tarefas.find(t=>t.id===edicao);
  if(edicao && !anterior) { avisar('Esta tarefa foi excluída em outra aba. Cancele a edição.',true); return; }
  const f=new FormData(e.target);
  const t={id:edicao??crypto.randomUUID(),titulo:f.get('titulo').trim(),materia:f.get('materia').trim(),dia:f.get('dia'),minutos:Number(f.get('minutos')),concluida:anterior?.concluida??false};
  if(salvar(edicao?tarefas.map(x=>x.id===edicao?t:x):[...tarefas,t])) { $('editor').hidden=true; edicao=null; }
};
$('periodo').onchange=renderizar; $('status').onchange=renderizar;
$('exportar').onclick=()=>{
  try {
    const bruto=localStorage.getItem(CHAVE) ?? JSON.stringify({versao:1,tarefas:[]});
    const url=URL.createObjectURL(new Blob([bruto],{type:'application/json'}));
    const a=document.createElement('a'); a.href=url; a.download=`agenda-${dataLocal(new Date())}.json`; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
    avisar('Backup exportado. Guarde o arquivo em um lugar seguro.');
  } catch (_) { avisar('Não foi possível exportar o armazenamento.',true); }
};
$('importar').onchange=async e=>{
  const arquivo=e.target.files[0]; if(!arquivo) return;
  try {
    if(arquivo.size>10*1024*1024) throw Error('O backup deve ter no máximo 10 MB.');
    const dados=JSON.parse(await arquivo.text());
    if(dados.versao!==1) throw Error('Formato de backup incompatível.');
    const novas=validar(dados.tarefas);
    if(confirm(`Substituir a agenda deste navegador pelas ${novas.length} tarefas do backup? Exporte a agenda atual antes, se precisar preservá-la.`)) {
      ler(); if(salvar(novas)) { $('editor').hidden=true; edicao=null; }
    }
  } catch (erro) { avisar(`Não foi possível importar: ${erro.message}`,true); }
  finally { e.target.value=''; }
};
window.addEventListener('storage',e=>{if(e.key===CHAVE || e.key===null) {ler();renderizar();}});
ler(); renderizar();
