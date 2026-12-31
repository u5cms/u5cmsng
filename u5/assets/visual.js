/*
 * u5CMS NG visual editor: a view on u5 source, not another format.
 *
 * toHtml(source) turns the part of the syntax that has an obvious visual
 * form (headings, bold/italic/..., lists, line breaks) into editable HTML.
 * Everything else - object references, [h:]...[:h] sections with HTML or
 * PHP, :dat commands, forms, unknown tokens - becomes a protected "chip"
 * that carries its exact source text. toSource(element) writes u5 source
 * again. A page can therefore be edited visually and in code alternately,
 * and stored pages never need converting.
 *
 * Model: the editable root is flat. Every line break of the source is one
 * <br>; block elements (h1-h3, ul/ol, block chips) stand between them.
 */
(function (global) {
  'use strict';

  var INLINE = { b: 'b', i: 'i', u: 'u', x: 's', h: 'mark', up: 'sup', dn: 'sub', m: 'code' };
  var TAG2SRC = { B: 'b', STRONG: 'b', I: 'i', EM: 'i', U: 'u', S: 'x', STRIKE: 'x', DEL: 'x', MARK: 'h', SUP: 'up', SUB: 'dn', CODE: 'm' };
  var HEAD = { 4: 'h1', 3: 'h2', 2: 'h3' };

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function attr(s) { return esc(s).replace(/"/g, '&quot;'); }

  function chipLabel(src) {
    var m;
    if ((m = /^\[h:\]<!--u5ng-chart\|([^|]*)\|/.exec(src))) return 'chart · ' + m[1];
    if (/^\[h:\]/.test(src)) {
      var lines = src.split('\n').length;
      return (/<\?php|<\?=/.test(src) ? 'PHP' : 'HTML') + ' · ' + lines + (lines === 1 ? ' line' : ' lines');
    }
    if ((m = /^\[(:*)([^:\[\]|]*)\]$/.exec(src))) return (m[1] ? '▣ ' : '→ ') + m[2];
    if (/:dat\]$/.test(src)) return 'dat · ' + ((src.split('|')[1] || '').trim() || '?');
    if ((m = /^\[\$\$\$:([^\]]*)\]$/.exec(src))) return '⤵ ' + m[1];
    if ((m = /^\[([^\]]*):([^:\]]*)\]$/.exec(src))) return (m[1].replace(/^:+/, '') || '→') + ' → ' + m[2];
    return src.length > 40 ? src.slice(0, 37) + '…' : src;
  }

  function chip(src, block) {
    var tag = block ? 'div' : 'span';
    return '<' + tag + ' class="u5chip' + (block ? ' block' : '') + '" contenteditable="false" data-src="' + attr(src) + '" title="' + attr(src.length > 400 ? src.slice(0, 400) + '…' : src) + '">' + esc(chipLabel(src)) + '</' + tag + '>';
  }

  /* Inline text (no line structure decisions except <br>). */
  function inline(text) {
    var out = '', stack = [], i = 0, m;
    var re = /\[(b|i|u|x|h|up|dn|m)\]|\[\/\]|\(¨|¨\)|\n|\[[^\[\]\n]*\]/g;
    while ((m = re.exec(text))) {
      out += esc(text.slice(i, m.index));
      i = re.lastIndex;
      var t = m[0];
      if (m[1]) { stack.push(INLINE[m[1]]); out += '<' + INLINE[m[1]] + '>'; }
      else if (t === '[/]') { if (stack.length) out += '</' + stack.pop() + '>'; else out += chip(t); }
      else if (t === '(¨') out += '[';
      else if (t === '¨)') out += ']';
      else if (t === '\n') out += '<br>';
      else out += chip(t);
    }
    out += esc(text.slice(i));
    while (stack.length) out += '</' + stack.pop() + '>';
    return out;
  }

  function list(kind, body) {
    var items = [], re = /---([\s\S]*?)---[ \t]*(?:\n|$)/g, m, rest = body.replace(/^\n/, '');
    var consumed = 0;
    while ((m = re.exec(rest))) { if (rest.slice(consumed, m.index).trim() !== '') return null; items.push(m[1]); consumed = re.lastIndex; }
    if (!items.length || rest.slice(consumed).trim() !== '') return null;
    var tag = kind === 'u' ? 'ul' : 'ol';
    return '<' + tag + '>' + items.map(function (it) { return '<li>' + inline(it) + '</li>'; }).join('') + '</' + tag + '>';
  }

  function toHtml(source) {
    var src = String(source || '').replace(/\r\n?/g, '\n');
    var out = '', i = 0, m;
    // Block-level constructs, in source order.
    var re = /\[h:\][\s\S]*?\[:h\]|\[(u|o):\]([\s\S]*?)\[:\1\]|\[\[\[\[([^\[\]\n]*)\]\]\]\]|\[\[\[([^\[\]\n]*)\]\]\]|\[\[([^\[\]\n]*)\]\]|\[fo:\][\s\S]*?\[:fo\]|\[t:\][\s\S]*?\[:t\]|\[pr:\][\s\S]*?\[:pr\]/g;
    while ((m = re.exec(src))) {
      out += inline(src.slice(i, m.index));
      i = re.lastIndex;
      var t = m[0];
      if (m[1]) {
        var l = /\[(?:u|o):\]/.test(m[2]) ? null : list(m[1], m[2]);
        out += l === null ? chip(t, true) : l;
      } else if (m[3] !== undefined) out += '<h1>' + inline(m[3]) + '</h1>';
      else if (m[4] !== undefined) out += '<h2>' + inline(m[4]) + '</h2>';
      else if (m[5] !== undefined) out += '<h3>' + inline(m[5]) + '</h3>';
      else out += chip(t, true);
    }
    return out + inline(src.slice(i));
  }

  function text(s) { return s.replace(/\u00a0/g, ' ').replace(/\[/g, '(¨').replace(/\]/g, '¨)'); }

  function walk(node, ctx) {
    var out = '';
    for (var n = node.firstChild; n; n = n.nextSibling) {
      if (n.nodeType === 3) { out += text(n.nodeValue); continue; }   // a newline a browser typed into a text node is a line break too
      if (n.nodeType !== 1) continue;
      var tag = n.tagName;
      if (n.classList && n.classList.contains('u5chip')) { out += n.getAttribute('data-src'); continue; }
      if (tag === 'BR') { out += '\n'; continue; }
      if (TAG2SRC[tag]) { var inner = walk(n, ctx); out += inner === '' ? '' : '[' + TAG2SRC[tag] + ']' + inner + '[/]'; continue; }
      if (tag === 'H1' || tag === 'H2' || tag === 'H3') {
        var k = tag === 'H1' ? 4 : tag === 'H2' ? 3 : 2;
        out += new Array(k + 1).join('[') + walk(n, ctx).replace(/\n/g, ' ') + new Array(k + 1).join(']');
        continue;
      }
      if (tag === 'UL' || tag === 'OL') {
        var kind = tag === 'UL' ? 'u' : 'o', items = '';
        for (var li = n.firstChild; li; li = li.nextSibling) {
          if (li.nodeType === 1 && li.tagName === 'LI') items += '---' + walk(li, ctx).replace(/\n+$/, '') + '---\n';
        }
        out += '[' + kind + ':]\n' + items + '[:' + kind + ']';
        continue;
      }
      if (tag === 'A' && n.getAttribute('href') && !n.classList.contains('u5chip')) {
        var href = n.getAttribute('href'), label = walk(n, ctx);
        out += (label && label !== text(href) ? label + ' ' : '') + '[l:]' + href + '[:l]';
        continue;
      }
      if (tag === 'DIV' || tag === 'P') {            // blocks a browser may create
        var block = walk(n, ctx);
        if (out !== '' && !/\n$/.test(out)) out += '\n';
        out += block;
        if (n.nextSibling && !/\n$/.test(block)) out += '\n';
        continue;
      }
      out += walk(n, ctx);
    }
    return out;
  }

  function toSource(root) { return walk(root, {}); }

  /* Would editing this source visually and saving it unchanged alter it? */
  function roundTrip(source) {
    var src = String(source || '').replace(/\r\n?/g, '\n');
    var box = document.createElement('div');
    box.innerHTML = toHtml(src);
    var back = toSource(box);
    return { same: back === src, source: src, back: back };
  }

  global.U5Visual = { toHtml: toHtml, toSource: toSource, roundTrip: roundTrip, chip: chip };
})(window);
