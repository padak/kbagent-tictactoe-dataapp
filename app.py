"""Keboola python-js data app: a JavaScript Tic-Tac-Toe game.

A minimal Flask shell serves a single self-contained HTML page; the game
itself is vanilla JavaScript running in the browser (unbeatable minimax AI).
The python-js runtime fronts this with nginx (8888 -> 127.0.0.1:5000).

Keboola POSTs `/` on startup as a health check, so the root route answers
both GET and POST.
"""

from flask import Flask

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tic-Tac-Toe — Keboola Data App</title>
<style>
  :root { --bg:#0f1117; --fg:#e6e6e6; --accent:#22c55e; --line:#2a2f3a; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, sans-serif; background:var(--bg);
         color:var(--fg); min-height:100vh; display:flex; flex-direction:column;
         align-items:center; justify-content:center; gap:1.2rem; padding:2rem; }
  h1 { margin:0; font-size:1.6rem; letter-spacing:.02em; }
  .sub { color:#8b93a7; margin-top:-0.6rem; font-size:.9rem; }
  #status { font-size:1.05rem; min-height:1.4em; font-weight:600; }
  #board { display:grid; grid-template-columns:repeat(3,96px);
           grid-template-rows:repeat(3,96px); gap:8px; }
  .cell { background:#171a22; border:1px solid var(--line); border-radius:12px;
          font-size:3rem; font-weight:700; cursor:pointer; color:var(--fg);
          display:flex; align-items:center; justify-content:center;
          transition:background .12s, transform .05s; }
  .cell:hover:not(.taken) { background:#1e2330; }
  .cell:active:not(.taken) { transform:scale(.97); }
  .cell.x { color:#60a5fa; } .cell.o { color:var(--accent); }
  .cell.win { background:#14532d; }
  .controls { display:flex; gap:.6rem; align-items:center; }
  button { background:var(--accent); color:#06210f; border:none; border-radius:10px;
           padding:.55rem 1rem; font-weight:700; cursor:pointer; font-size:.95rem; }
  button.secondary { background:#222838; color:var(--fg); }
  .score { display:flex; gap:1.2rem; color:#8b93a7; font-size:.9rem; }
  .score b { color:var(--fg); }
  footer { color:#5b6373; font-size:.78rem; margin-top:.6rem; }
</style>
</head>
<body>
  <h1>Tic-Tac-Toe</h1>
  <div class="sub">You are <b style="color:#60a5fa">X</b> · the app is <b style="color:#22c55e">O</b> (unbeatable)</div>
  <div id="status">Your move.</div>
  <div id="board"></div>
  <div class="score">
    <span>Wins: <b id="w">0</b></span>
    <span>Losses: <b id="l">0</b></span>
    <span>Draws: <b id="d">0</b></span>
  </div>
  <div class="controls">
    <button id="reset">New game</button>
    <button id="mode" class="secondary">Mode: Hard</button>
  </div>
  <footer>Served as a Keboola Data App (python-js) · deployed from git via kbagent</footer>
<script>
const HUMAN="X", AI="O";
let board, over, hard=true, score={w:0,l:0,d:0};
const boardEl=document.getElementById("board"), statusEl=document.getElementById("status");
const LINES=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];

function winner(b){
  for(const [a,c,d] of LINES){ if(b[a]&&b[a]===b[c]&&b[a]===b[d]) return {p:b[a],line:[a,c,d]}; }
  if(b.every(Boolean)) return {p:"draw",line:[]};
  return null;
}
function minimax(b,player){
  const res=winner(b);
  if(res){ if(res.p===AI) return {score:10}; if(res.p===HUMAN) return {score:-10}; return {score:0}; }
  let best = player===AI ? {score:-Infinity} : {score:Infinity};
  for(let i=0;i<9;i++){ if(!b[i]){ b[i]=player;
    const s=minimax(b, player===AI?HUMAN:AI).score; b[i]="";
    if(player===AI ? s>best.score : s<best.score) best={score:s,move:i};
  }}
  return best;
}
function aiMove(){
  const empty=[...board.keys()].filter(i=>!board[i]);
  if(!empty.length) return;
  let move;
  if(hard) move=minimax([...board], AI).move;
  else move=empty[Math.floor(Math.random()*empty.length)];
  board[move]=AI;
}
function render(res){
  boardEl.querySelectorAll(".cell").forEach((c,i)=>{
    c.textContent=board[i]||""; c.className="cell"+(board[i]?" taken "+board[i].toLowerCase():"");
    if(res&&res.line.includes(i)) c.classList.add("win");
  });
  document.getElementById("w").textContent=score.w;
  document.getElementById("l").textContent=score.l;
  document.getElementById("d").textContent=score.d;
}
function finish(res){
  over=true;
  if(res.p==="draw"){ score.d++; statusEl.textContent="Draw."; }
  else if(res.p===HUMAN){ score.w++; statusEl.textContent="You win! 🎉"; }
  else { score.l++; statusEl.textContent="The app wins."; }
  render(res);
}
function play(i){
  if(over||board[i]) return;
  board[i]=HUMAN; let res=winner(board);
  if(res){ finish(res); return; }
  aiMove(); res=winner(board);
  if(res){ finish(res); return; }
  statusEl.textContent="Your move."; render();
}
function newGame(){
  board=Array(9).fill(""); over=false; statusEl.textContent="Your move.";
  boardEl.innerHTML="";
  for(let i=0;i<9;i++){ const c=document.createElement("div");
    c.className="cell"; c.addEventListener("click",()=>play(i)); boardEl.appendChild(c); }
  render();
}
document.getElementById("reset").addEventListener("click", newGame);
document.getElementById("mode").addEventListener("click", e=>{
  hard=!hard; e.target.textContent="Mode: "+(hard?"Hard":"Easy");
});
newGame();
</script>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    return PAGE


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
