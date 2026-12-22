import {test} from 'node:test';import assert from 'node:assert/strict';
import {cleanAnswer,answerRuns,renderAnswerInto} from '../modules/brianos/intelligence/answer-renderer.js';
test('website citation and URL controls never appear as private-use glyphs or reference IDs',()=>{
 const raw='O **BrianOS** está em urlhttps://github.com/jaysanthosh/BrianOS. Veja citeturn703791view1';
 const clean=cleanAnswer(raw);assert.ok(!/[\uE200-\uE20F]/.test(clean));assert.ok(!clean.includes('turn703791'));assert.ok(clean.includes('https://github.com/jaysanthosh/BrianOS'));
 assert.ok(answerRuns(raw).some(r=>r.kind==='strong' && r.text==='BrianOS'));
 assert.ok(answerRuns(raw).some(r=>r.kind==='link' && r.url==='https://github.com/jaysanthosh/BrianOS'));
 assert.equal(cleanAnswer('Answer citeturn_incomplete'),'Answer ');
});
test('inline markdown and links render as safe nodes; HTML remains literal text',()=>{
 const nodes=[];const doc={createDocumentFragment:()=>({append:n=>nodes.push(n)}),createTextNode:text=>({text}),createElement:tag=>({tag})};const target={ownerDocument:doc,replaceChildren(){}};
 renderAnswerInto(target,'<img onerror=alert(1)> **bold** `code` [link](https://example.com) [bad](javascript:alert(1))',()=>{});
 assert.ok(nodes.some(n=>n.text?.includes('<img')));assert.ok(nodes.some(n=>n.tag==='strong' && n.textContent==='bold'));assert.ok(nodes.some(n=>n.tag==='code'));
 assert.equal(nodes.filter(n=>n.tag==='a').length,1);assert.equal(nodes.find(n=>n.tag==='a').href,'https://example.com');
});
