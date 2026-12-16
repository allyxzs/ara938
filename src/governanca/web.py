"""Página da sala de conselho: mesa oval vista de cima com cadeiras
nomeadas ao redor, ata pautada ao lado, matriz papel x ação e bilhetes
de conflito. Inline, sem CDN."""

import json

from .core import CONSELHO_DEMO

_DEMO_JSON = json.dumps(CONSELHO_DEMO, ensure_ascii=False, indent=2)

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 938 — Sala de Conselho</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#f0e4c8;
    background:#2b1c10;
    background-image:repeating-linear-gradient(90deg,#2b1c10 0 118px,#241708 118px 122px,#31200f 122px 240px)}
  .sala{max-width:1120px;margin:24px auto;padding:8px 22px 36px}
  .placa{margin:0 auto 14px;max-width:760px;text-align:center;background:#8a6a2f;
    border:3px solid #c9a44e;outline:2px solid #5e451f;border-radius:6px;
    padding:14px 20px 12px;box-shadow:0 10px 24px rgba(0,0,0,.55)}
  .placa h1{margin:0;font-size:29px;letter-spacing:3px;text-transform:uppercase;color:#fff6d8;
    text-shadow:0 2px 0 #5e451f}
  .placa p{margin:5px 0 0;font-style:italic;color:#f4e3ae;font-size:14.5px}
  .aviso{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;background:#fff3cf;color:#5e451f;
    border:1px dashed #a8842c;border-radius:4px;padding:8px 12px;margin:14px auto;max-width:900px;
    text-align:center}
  .palco{display:grid;grid-template-columns:1.25fr 1fr;gap:26px;align-items:start}
  @media(max-width:860px){.palco{grid-template-columns:1fr}}
  /* tapete verde da sala, mesa oval de mogno vista de cima */
  .tapete{background:#274435;border:6px double #c9a44e;border-radius:10px;
    box-shadow:inset 0 0 60px rgba(0,0,0,.55),0 16px 34px rgba(0,0,0,.5);
    padding:14px;position:relative}
  .tapete h2,.ata h2{margin:2px 0 8px;font-size:14px;letter-spacing:3px;
    text-transform:uppercase;text-align:center}
  .tapete h2{color:#d8c690}
  .mesa-wrap{position:relative;height:430px}
  .mesa{position:absolute;left:50%;top:50%;width:64%;height:56%;
    transform:translate(-50%,-50%);border-radius:50%;
    background:radial-gradient(ellipse at 50% 42%,#8a5632 0 52%,#6e3f20 68%,#4e2a12 88%,#3a1e0b 100%);
    border:5px solid #2e1707;box-shadow:0 18px 30px rgba(0,0,0,.6),inset 0 0 0 8px rgba(201,164,78,.35),
      inset 0 0 44px rgba(0,0,0,.5)}
  .mesa .centro{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);
    text-align:center;color:#f4e3ae}
  .mesa .centro .sino{font-size:30px}
  .mesa .centro div{font-size:12px;letter-spacing:3px;text-transform:uppercase;margin-top:2px}
  .mesa .centro small{font-family:ui-monospace,monospace;font-size:11px;color:#e6d29a}
  .cadeira{position:absolute;width:104px;transform:translate(-50%,-50%);text-align:center}
  .cadeira .encosto{background:#3d5a43;border:3px solid #22392a;border-radius:16px 16px 8px 8px;
    padding:9px 4px 7px;box-shadow:0 8px 14px rgba(0,0,0,.55),inset 0 0 0 2px rgba(201,164,78,.5)}
  .cadeira.alerta .encosto{background:#6e3226;border-color:#3f1a12}
  .cadeira .nome{background:#c9a44e;color:#3a2a08;font-size:13.5px;font-weight:bold;
    letter-spacing:1px;border-radius:3px;padding:2px 6px;display:inline-block;
    box-shadow:0 2px 0 #7a5c2e}
  .cadeira .papel{color:#e9dcb8;font-size:11.5px;font-style:italic;margin-top:4px;
    text-shadow:0 1px 2px #000}
  .legenda{font-family:ui-monospace,monospace;font-size:11.5px;color:#cdbd8d;
    text-align:center;margin-top:6px}
  /* ata pautada */
  .ata{background:#fbf3da;color:#3d2a16;border-radius:3px;padding:18px 20px 16px 46px;
    box-shadow:0 16px 34px rgba(0,0,0,.5);position:relative;
    background-image:linear-gradient(90deg,transparent 34px,#d98a7a 34px,#d98a7a 36px,transparent 36px),
      repeating-linear-gradient(#fbf3da 0 27px,#d9cba4 27px 28px)}
  .ata h2{color:#7a5c2e}
  .ata .resumo{font-family:ui-monospace,monospace;font-size:12.5px;text-align:center;
    margin-bottom:10px;color:#5e451f}
  .lancamento{padding:7px 0 8px;border-bottom:1px dotted #b9a888;position:relative}
  .lancamento b{letter-spacing:.5px}
  .lancamento .detalhe{font-size:13.5px;line-height:1.45}
  .lancamento .motivo{font-size:12.5px;font-style:italic;color:#7a5c2e}
  .carimbo{float:right;transform:rotate(-7deg);border:2.5px solid;border-radius:4px;
    padding:1px 8px;font-size:12px;font-weight:bold;letter-spacing:2px;text-transform:uppercase;
    margin-left:10px;background:rgba(251,243,218,.75)}
  .carimbo.aprovada{color:#2e6f5e}.carimbo.pendente{color:#a8842c}.carimbo.rejeitada{color:#b03a2e}
  h2.secao{letter-spacing:3px;text-transform:uppercase;font-size:15px;color:#d8c690;margin:30px 0 10px}
  .quadro{background:#fbf3da;color:#3d2a16;border:6px solid #4e2a12;border-radius:6px;
    padding:16px 18px;overflow-x:auto;box-shadow:0 14px 28px rgba(0,0,0,.5)}
  table.matriz{border-collapse:collapse;font-family:ui-monospace,monospace;font-size:12.5px;width:100%}
  table.matriz th,table.matriz td{border:1px solid #c9b48a;padding:7px 8px;text-align:center}
  table.matriz th{background:#efe2bc;color:#5e451f}
  table.matriz td.papel{text-align:right;font-family:Georgia,serif;font-size:14px;background:#fffaf0}
  td.permitido{color:#2e6f5e;font-weight:bold}td.proibido{color:#8a2f27;font-weight:bold}
  td.conflito{background:#f3d9d4;color:#b03a2e;font-weight:bold}td.sem_regra{color:#b9a888}
  .quempode{font-family:ui-monospace,monospace;font-size:12.5px;margin-top:12px;line-height:1.7}
  .bilhetes{display:flex;flex-wrap:wrap;gap:14px}
  .bilhete{background:#fff3a6;color:#4a3a08;width:238px;padding:14px 14px 12px;font-size:13.5px;
    box-shadow:0 10px 18px rgba(0,0,0,.45);position:relative}
  .bilhete:nth-child(odd){transform:rotate(-1.6deg)} .bilhete:nth-child(even){transform:rotate(1.3deg)}
  .bilhete::before{content:"";position:absolute;top:-8px;left:50%;width:16px;height:16px;
    border-radius:50%;background:#b03a2e;box-shadow:0 3px 5px rgba(0,0,0,.5)}
  .bilhete b{display:block;font-family:ui-monospace,monospace;font-size:11.5px;
    letter-spacing:1px;text-transform:uppercase;margin-bottom:5px;color:#8a2f27}
  textarea{width:100%;min-height:300px;background:#1d1206;color:#f0e4c8;
    border:2px solid #8a6a2f;border-radius:6px;padding:14px;
    font-family:ui-monospace,Menlo,monospace;font-size:12.5px;line-height:1.55}
  button{margin-top:14px;background:#8a6a2f;color:#fff6d8;border:2px solid #c9a44e;border-radius:6px;
    font-family:Georgia,serif;font-size:16px;letter-spacing:1px;padding:10px 26px;cursor:pointer;
    box-shadow:0 6px 14px rgba(0,0,0,.5)}
  button:hover{background:#a07c38}
  .erro{color:#f0a49a;font-family:ui-monospace,monospace;font-size:13px;margin-top:10px}
  footer{margin-top:30px;text-align:center;color:#cdbd8d;font-style:italic;font-size:13px}
</style>
</head>
<body>
<div class="sala">
  <div class="placa">
    <h1>Sala de Conselho · ARA 938</h1>
    <p>Governança de Agentes — regras, papéis e responsabilidade, com a ata aberta.</p>
  </div>
  <div class="aviso">⚠ Simulação rotulada: conselho, agentes e propostas fictícios — não governa
  agente real nenhum, não executa ação nenhuma, sem rede. Roda só aqui (127.0.0.1:9380).</div>

  <div class="palco">
    <div class="tapete">
      <h2>Quem senta à mesa</h2>
      <div class="mesa-wrap" id="mesaWrap">
        <div class="mesa"><div class="centro"><div class="sino">🔔</div>
          <div>Conselho</div><small id="centroInfo">—</small></div></div>
      </div>
      <div class="legenda">cadeira vermelha = agente citado num conflito ou proposta rejeitada</div>
    </div>
    <div class="ata">
      <h2>Ata — trilha de responsabilidade</h2>
      <div class="resumo" id="resumo">—</div>
      <div id="ata"></div>
    </div>
  </div>

  <h2 class="secao">Matriz de papéis × ações</h2>
  <div class="quadro">
    <table class="matriz" id="matriz"></table>
    <div class="quempode" id="quemPode"></div>
  </div>

  <h2 class="secao">Bilhetes de conflito pregados na parede</h2>
  <div class="bilhetes" id="conflitos"></div>

  <h2 class="secao">Seu conselho (JSON fictício, editável)</h2>
  <textarea id="entrada" spellcheck="false"></textarea>
  <button id="auditar">Convocar e auditar</button>
  <div class="erro" id="erro"></div>
  <footer>✓ permitido · ✗ proibido · ! permite e proíbe · — sem regra ·
  quem propõe não aprova a própria ação</footer>
</div>
<script>
const DEMO = __DEMO_JSON__;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const SIMBOLO={permitido:'✓',proibido:'✗',conflito:'!',sem_regra:'—'};
function desenhar(r){
  document.getElementById('centroInfo').textContent=
    r.resumo.n_agentes+' agentes · '+r.resumo.n_papeis+' papéis · '+r.resumo.n_conflitos+' conflitos';
  document.getElementById('resumo').textContent=
    r.resumo.aprovadas+' aprovada(s) · '+r.resumo.pendentes+' pendente(s) · '+
    r.resumo.rejeitadas+' rejeitada(s)';
  const alerta=new Set();
  r.conflitos.forEach(c=>{if(c.agente)alerta.add(c.agente);});
  r.trilha.forEach(t=>{if(t.veredito==='rejeitada')alerta.add(t.proponente);});
  const wrap=document.getElementById('mesaWrap');
  wrap.querySelectorAll('.cadeira').forEach(e=>e.remove());
  r.agentes.forEach((a,i)=>{
    const ang=-Math.PI/2 + i*2*Math.PI/Math.max(1,r.agentes.length);
    const x=50+Math.cos(ang)*41, y=50+Math.sin(ang)*40;
    const div=document.createElement('div');
    div.className='cadeira'+(alerta.has(a.nome)?' alerta':'');
    div.style.left=x+'%'; div.style.top=y+'%';
    div.innerHTML='<div class="encosto"><span class="nome">'+esc(a.nome)+'</span>'+
      '<div class="papel">'+esc(a.papeis.join(' · ')||'sem papel')+'</div></div>';
    wrap.appendChild(div);
  });
  document.getElementById('ata').innerHTML=r.trilha.map(t=>{
    const regra=t.regra_aplicada?
      'aprovadores '+t.regra_aplicada.aprovadores.join(', ')+', quórum '+t.regra_aplicada.quorum:
      'sem regra de aprovação';
    const invalidas=t.aprovacoes_invalidas.map(x=>
      '<div class="motivo">aprovação inválida de '+esc(x.agente)+': '+esc(x.motivo)+'</div>').join('');
    return '<div class="lancamento"><span class="carimbo '+t.veredito+'">'+t.veredito+'</span>'+
      '<b>'+esc(t.id)+' · '+esc(t.acao)+'</b>'+
      '<div class="detalhe">proponente <b>'+esc(t.proponente)+'</b> ('+
      esc(t.papeis_proponente.join(', ')||'sem papel')+') · aprovações válidas: '+
      esc(t.aprovacoes_validas.join(', ')||'nenhuma')+'<br>regra: '+esc(regra)+'</div>'+
      invalidas+t.motivos.map(m=>'<div class="motivo">'+esc(m)+'</div>').join('')+'</div>';
  }).join('') || '<div class="lancamento">nenhuma proposta na ata</div>';
  let tabela='<tr><th>papel \\\\ ação</th>'+r.acoes.map(a=>'<th>'+esc(a)+'</th>').join('')+'</tr>';
  r.papeis.forEach(p=>{
    tabela+='<tr><td class="papel">'+esc(p)+'</td>'+r.acoes.map(a=>{
      const e=r.matriz[p][a];
      return '<td class="'+e+'" title="'+e+'">'+SIMBOLO[e]+'</td>';
    }).join('')+'</tr>';
  });
  document.getElementById('matriz').innerHTML=tabela;
  document.getElementById('quemPode').innerHTML=r.acoes.map(a=>{
    const q=r.quem_pode[a];
    return '<div><b>'+esc(a)+'</b>: executa ['+esc(q.executar.join(', ')||'ninguém')+
      '] · aprova ['+esc(q.aprovar.join(', ')||'ninguém')+'] · quórum '+
      (q.quorum===null?'—':q.quorum)+'</div>';
  }).join('');
  document.getElementById('conflitos').innerHTML=r.conflitos.map(c=>
    '<div class="bilhete"><b>'+esc(c.tipo)+'</b>'+esc(c.detalhe)+'</div>').join('')
    || '<div class="bilhete"><b>sem conflitos</b>o conselho está em ordem (nesta simulação)</div>';
}
async function auditar(dados){
  const erro=document.getElementById('erro'); erro.textContent='';
  const r=await fetch('/api/auditar',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(dados||{})});
  const corpo=await r.json();
  if(!r.ok){ erro.textContent='O conselho recusou: '+(corpo.erro||r.status); return; }
  desenhar(corpo);
}
document.getElementById('entrada').value=JSON.stringify(DEMO,null,2);
document.getElementById('auditar').onclick=()=>{
  try{ auditar(JSON.parse(document.getElementById('entrada').value)); }
  catch(e){ document.getElementById('erro').textContent='JSON inválido: '+e.message; }
};
auditar(DEMO);
</script>
</body>
</html>
""".replace("__DEMO_JSON__", _DEMO_JSON)
