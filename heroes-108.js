/* =====================================================================
   GNS · 108명 공용 영웅 엔진 — heroes-108.js
   5속성(🔥불 22 · 💧물 22 · 🌿풀 22 · ✨빛 21 · 🌑어둠 21) = 108명 · 등급 N/R/SR/SSR/MYTHIC
   상성: 불>풀>물>불 (유리 1.3배 · 불리 0.8배) · 빛↔어둠 (서로 1.3배)
   window.GNS_HEROES_108 · window.getHero108SVG(id, opts) · window.GNS_SHARED
   battle / defense / pet / shop 이 함께 쓰는 공용 파일입니다. (generated)
   ===================================================================== */
const HEROES_108 = [
/*   1 */ { id:'gauss', no:1, name:'가우스', en:'C. F. GAUSS', title:'수열의 지배자', elem:'fire', tier:'MYTHIC', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:5400,
    desc:'1부터 100까지를 한 번에 더해 버린 연산의 제왕', atk:352, hp:1980, spd:84, range:1.55, glyph:'Σ',
    lSkill:{ name:'등차수열 一撃', cd:3, power:0.75, type:'multihit', hits:2, desc:'적 1명에게 75% × 2연타' },
    rSkill:{ name:'수열의 정점', power:3.88, type:'burst', desc:'적 1명에게 388% 필살 · 방어 30% 무시' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2F5FA8', coat:'#2B4B7C', coat2:'#1A3256', trim:'#F2C868', pants:'#1E3557', boot:'#13243C', cape:'#B5442F', cape2:'#7E2A1E', style:'spiky', beard:'none', acc:'crown', prop:'staff', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*   2 */ { id:'euler', no:2, name:'오일러', en:'L. EULER', title:'한 붓 그리기의 현자', elem:'fire', tier:'SSR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'불의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:1800,
    desc:'다리 하나로 수학의 모든 길을 이어 붙인 현자', atk:284, hp:1720, spd:88, range:1.95, glyph:'e^iπ',
    lSkill:{ name:'쾨니히스베르크 다리', cd:3, power:1.69, type:'chain', desc:'적 3명에게 169% 연쇄 피해' },
    rSkill:{ name:'오일러 항등식', power:2.44, type:'chain', desc:'적 전체에게 244% 연쇄 필살' },
    look:{skin:'#F7D8BC', skinD:'#E2AF8C', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#5A6B8C', coat:'#2A3A6B', coat2:'#1A2648', trim:'#F2C868', pants:'#1C2947', boot:'#111A2E', cape:'#7A2C36', cape2:'#4E1A22', style:'curl', beard:'none', acc:'none', prop:'quill', eyeStyle:'normal', brow:'gentle', mouth:'soft', blush:0.42} },
/*   3 */ { id:'fermat', no:3, name:'페르마', en:'P. DE FERMAT', title:'여백의 수수께끼', elem:'fire', tier:'SR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:760,
    desc:'여백이 좁아 증명을 적지 못한 정수론의 승부사', atk:246, hp:1440, spd:92, range:1.4, glyph:'aⁿ+bⁿ',
    lSkill:{ name:'최후의 정리', cd:3, power:1.8, type:'burst', desc:'적 1명에게 공격력 180% 폭딜' },
    rSkill:{ name:'여백은 좁다', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#4B3228', hairD:'#2E1C15', eye:'#8A5A22', coat:'#7C2E33', coat2:'#521C21', trim:'#F2C868', pants:'#3A2020', boot:'#241313', cape:'#3C2430', cape2:'#26151C', style:'swept', beard:'short', acc:'none', prop:'sword', eyeStyle:'narrow', brow:'easy', mouth:'smirk', blush:0.34} },
/*   4 */ { id:'riemann', no:4, name:'리만', en:'B. RIEMANN', title:'곡면의 사색가', elem:'fire', tier:'SR', role:'약화', passive:{kind:'pierce', name:'불의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:690,
    desc:'곡면 위에 수의 질서를 그려낸 사색가', atk:214, hp:1620, spd:78, range:2.35, glyph:'ζ(s)',
    lSkill:{ name:'리만 가설', cd:3, power:0.21, type:'weaken', desc:'적 전체 방어 −21% (2R) + 90% 피해' },
    rSkill:{ name:'임계선 붕괴', power:0.35, type:'weaken', desc:'적 전체 공격 −35% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F5D6BA', skinD:'#DFAB88', hair:'#2A2430', hairD:'#161119', eye:'#4A3A66', coat:'#3C2A55', coat2:'#241640', trim:'#C9A45A', pants:'#2A1E3A', boot:'#181022', cape:'#5A2038', cape2:'#341020', style:'curl', beard:'long', acc:'none', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.2} },
/*   5 */ { id:'pythagoras', no:5, name:'피타고라스', en:'PYTHAGORAS', title:'황금비의 스승', elem:'grass', tier:'MYTHIC', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:5200,
    desc:'직각삼각형 하나로 우주의 조화를 들여다본 스승', atk:330, hp:2140, spd:76, range:1.7, glyph:'√2',
    lSkill:{ name:'황금비의 균형', cd:3, power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R)' },
    rSkill:{ name:'황금비 성역', power:0.43, type:'buff', desc:'아군 전체 공격력 +43% (2R) · HP 15% 회복' },
    look:{skin:'#F8DCC2', skinD:'#E4B694', hair:'#F2EEE2', hairD:'#C6BFA8', eye:'#3C8A6A', coat:'#F3EBD6', coat2:'#D8C9A6', trim:'#E0B552', pants:'#E8DEC4', boot:'#9A7A44', cape:'#2F7A6A', cape2:'#1B4E44', style:'long', beard:'long', acc:'laurel', prop:'staff', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*   6 */ { id:'euclid', no:6, name:'유클리드', en:'EUCLID', title:'원론의 수호자', elem:'grass', tier:'SSR', role:'수호', counter:0.35, passive:{kind:'counter', name:'풀의 철벽', desc:'피격 시 35% 확률로 반격'}, price:1900,
    desc:'다섯 공준으로 기하학의 뼈대를 세운 수호자', atk:236, hp:2060, spd:66, range:1.3, glyph:'∠',
    lSkill:{ name:'원론 5공준', cd:4, power:0.21, type:'guard', desc:'아군 전체 보호막 21% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'원론의 방벽', power:0.37, type:'guard', desc:'아군 전체 보호막 37% · 받는 피해 −45% (2R)' },
    look:{skin:'#F2D3B4', skinD:'#DCA983', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#4E6A48', coat:'#4E6B45', coat2:'#334A2C', trim:'#D9B45E', pants:'#3A4A2E', boot:'#25301E', cape:'#7A6A3A', cape2:'#4E4222', style:'long', beard:'long', acc:'laurel', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.24} },
/*   7 */ { id:'descartes', no:7, name:'데카르트', en:'R. DESCARTES', title:'좌표의 철학자', elem:'grass', tier:'SR', role:'약화', passive:{kind:'pierce', name:'풀의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:720,
    desc:'생각하는 나를 좌표 위에 세운 철학자', atk:226, hp:1560, spd:82, range:1.85, glyph:'x·y',
    lSkill:{ name:'좌표의 족쇄', cd:3, power:0.21, type:'weaken', desc:'적 전체 방어 −21% (2R) + 90% 피해' },
    rSkill:{ name:'좌표 봉인', power:0.35, type:'weaken', desc:'적 전체 공격 −35% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F6D8BE', skinD:'#E0AE8A', hair:'#5A3C2A', hairD:'#382315', eye:'#3E6A8A', coat:'#2E6B6A', coat2:'#1C4746', trim:'#E8DCC0', pants:'#243E3E', boot:'#152626', cape:'#E8DCC8', cape2:'#B8A98E', style:'wavy', beard:'stache', acc:'none', prop:'sword', eyeStyle:'narrow', brow:'easy', mouth:'smirk', blush:0.3} },
/*   8 */ { id:'archimedes', no:8, name:'아르키메데스', en:'ARCHIMEDES', title:'지렛대의 거인', elem:'grass', tier:'SSR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'풀의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:1750,
    desc:'지렛대 하나로 세계를 들겠다고 말한 거인', atk:268, hp:1880, spd:72, range:2.1, glyph:'π',
    lSkill:{ name:'지렛대의 반격', cd:3, power:1.69, type:'chain', desc:'적 3명에게 169% 연쇄 피해' },
    rSkill:{ name:'지렛대 대반격', power:2.44, type:'chain', desc:'적 전체에게 244% 연쇄 필살' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#C9C3B6', hairD:'#948E80', eye:'#6A4A2A', coat:'#A86A32', coat2:'#7A471E', trim:'#F2C868', pants:'#6A4522', boot:'#3E2812', cape:'#8E2C2A', cape2:'#5A1817', style:'bald', beard:'long', acc:'none', prop:'spear', eyeStyle:'wide', brow:'playful', mouth:'open', blush:0.4} },
/*   9 */ { id:'newton', no:9, name:'뉴턴', en:'I. NEWTON', title:'만유인력의 왕', elem:'water', tier:'MYTHIC', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'물의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:5500,
    desc:'사과 하나에서 만유인력을 캐낸 왕', atk:366, hp:1900, spd:90, range:1.6, glyph:'F=ma',
    lSkill:{ name:'프린키피아 강타', cd:3, power:0.55, type:'multihit', hits:3, desc:'적 1명에게 55% × 3연타' },
    rSkill:{ name:'만유인력 붕괴', power:3.88, type:'burst', desc:'적 1명에게 388% 필살 · 방어 30% 무시' },
    look:{skin:'#F8DAC0', skinD:'#E3B08D', hair:'#6B4A32', hairD:'#43291A', eye:'#3A6AA8', coat:'#29456E', coat2:'#182C4A', trim:'#F2C868', pants:'#1E3450', boot:'#12233A', cape:'#2E5A8E', cape2:'#1A3760', style:'curl', beard:'none', acc:'none', prop:'orb', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.24} },
/*  10 */ { id:'pascal', no:10, name:'파스칼', en:'B. PASCAL', title:'확률의 기도자', elem:'water', tier:'SSR', role:'회복', passive:{kind:'regen', name:'물의 재생', desc:'매 턴 최대 HP 3% 회복'}, price:1850,
    desc:'기도하며 확률을 세운 다정한 사색가', atk:222, hp:1900, spd:80, range:1.95, glyph:'C(n,k)',
    lSkill:{ name:'파스칼의 기도', cd:3, power:0.29, type:'heal', desc:'가장 위험한 아군 HP 29% 회복' },
    rSkill:{ name:'무한의 기도', power:0.42, type:'heal', desc:'아군 전체 HP 42% 회복 · 2R 재생' },
    look:{skin:'#F7D9BF', skinD:'#E2AF8D', hair:'#5A3E2E', hairD:'#382418', eye:'#3E7AA8', coat:'#E9EEF6', coat2:'#C3CFE0', trim:'#C9A45A', pants:'#DCE4F0', boot:'#8A7A62', cape:'#4A6AA8', cape2:'#2C4478', style:'long', beard:'none', acc:'none', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.52} },
/*  11 */ { id:'einstein', no:11, name:'아인슈타인', en:'A. EINSTEIN', title:'시공의 여행자', elem:'water', tier:'MYTHIC', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'물의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:5300,
    desc:'시공간을 휘어 시간마저 늦춘 여행자', atk:340, hp:2020, spd:86, range:2.55, glyph:'E=mc²',
    lSkill:{ name:'상대성 폭풍', cd:3, power:1.95, type:'chain', desc:'적 3명에게 195% 연쇄 피해' },
    rSkill:{ name:'시공 붕괴', power:1.06, type:'aoe', desc:'적 전체에게 공격력 106% 동시 광역 피해' },
    look:{skin:'#F2D2B4', skinD:'#DCA984', hair:'#D6D2CA', hairD:'#A29B90', eye:'#5A462E', coat:'#4A4A52', coat2:'#303038', trim:'#B8B2A6', pants:'#3A3A42', boot:'#222228', cape:'#3E5A7A', cape2:'#263A52', style:'messy', beard:'stache', acc:'none', prop:'staff', eyeStyle:'wide', brow:'playful', mouth:'open', blush:0.44} },
/*  12 */ { id:'ada', no:12, name:'에이다 러브레이스', en:'A. LOVELACE', title:'해석기관의 설계자', elem:'water', tier:'SR', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:800,
    desc:'해석기관에 최초의 알고리즘을 심은 설계자', atk:218, hp:1580, spd:84, range:2.25, glyph:'0101',
    lSkill:{ name:'최초의 알고리즘', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'해석기관 기동', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#F8DCC4', skinD:'#E4B391', hair:'#2E2630', hairD:'#1A141E', eye:'#2F7A6A', coat:'#6A3E7A', coat2:'#482654', trim:'#F2C868', pants:'#4A2C56', boot:'#2A1830', cape:'#8A5AA8', cape2:'#5E3680', style:'wavy', beard:'none', acc:'headband', prop:'fan', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.48} },
/*  13 */ { id:'fractio', no:13, name:'프락티오', en:'FRACTIO', title:'분수의 수호자', elem:'light', tier:'N', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:80,
    desc:'분수 하나로 적의 진형을 갈라놓는 계산의 문지기', atk:120, hp:1000, spd:73, range:1.9, glyph:'½',
    lSkill:{ name:'약분 베기', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'통분 대폭풍', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#7C2E33', coat2:'#521C21', trim:'#F2C868', pants:'#3A2020', boot:'#241313', cape:'#3C2430', cape2:'#26151C', style:'long', beard:'none', acc:'headband', prop:'fan', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.28} },
/*  14 */ { id:'prime', no:14, name:'프라임', en:'PRIME', title:'소수의 수호자', elem:'fire', tier:'N', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:90,
    desc:'1과 자기 자신만이 통과하는 소수의 관문', atk:137, hp:940, spd:75, range:1.51, glyph:'7',
    lSkill:{ name:'소수 찌르기', cd:3, power:1.33, type:'burst', desc:'적 1명에게 공격력 133% 폭딜' },
    rSkill:{ name:'메르센 소수격', power:2.19, type:'burst', desc:'적 1명에게 219% 필살 · 방어 30% 무시' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#A6402C', coat2:'#6E2416', trim:'#F2C868', pants:'#4A2418', boot:'#2A140C', cape:'#7A2A20', cape2:'#4A1610', style:'bun', beard:'stache', acc:'helmet', prop:'spear', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  15 */ { id:'equal', no:15, name:'이퀄', en:'EQUAL', title:'방정식의 수호자', elem:'fire', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'불의 철벽', desc:'피격 시 35% 확률로 반격'}, price:100,
    desc:'양팔 저울의 균형을 끝까지 지키는 방정식의 문지기', atk:115, hp:1110, spd:68, range:1.4, glyph:'=',
    lSkill:{ name:'양변 방패', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'해의 균형', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#B5452F', coat2:'#7A2A1C', trim:'#FFD98A', pants:'#4A2A1E', boot:'#2A1810', cape:'#5A1A22', cape2:'#34101A', style:'swept', beard:'none', acc:'none', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  16 */ { id:'ahmose', no:16, name:'아메스', en:'AHMOSE', title:'파피루스 계산관', elem:'fire', tier:'N', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:110,
    desc:'린드 파피루스를 풀어낸 고대 이집트의 서기', atk:140, hp:970, spd:75, range:1.63, glyph:'1/64',
    lSkill:{ name:'파피루스 참격', cd:3, power:0.44, type:'multihit', hits:4, desc:'적 1명에게 44% × 4연타' },
    rSkill:{ name:'나일의 분수식', power:2.19, type:'burst', desc:'적 1명에게 219% 필살 · 방어 30% 무시' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#8E3A24', coat2:'#5C2214', trim:'#E6C27A', pants:'#3E241C', boot:'#241410', cape:'#2E3C4A', cape2:'#1A2430', style:'ponytail', beard:'none', acc:'headband', prop:'quill', eyeStyle:'sharp', brow:'stern', mouth:'firm', blush:0.46} },
/*  17 */ { id:'liuhui', no:17, name:'리우후이', en:'LIU HUI', title:'구장산술의 계산관', elem:'fire', tier:'N', role:'약화', passive:{kind:'pierce', name:'불의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:120,
    desc:'원주율을 3.14까지 좁혀낸 동방의 계산 장인', atk:128, hp:980, spd:72, range:2.15, glyph:'π',
    lSkill:{ name:'구장산술', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'원주율 3.1416', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#6E2A3A', coat2:'#481A26', trim:'#F0D9A0', pants:'#3A1E28', boot:'#221016', cape:'#8A2A2A', cape2:'#54161A', style:'wavy', beard:'short', acc:'turban', prop:'staff', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.34} },
/*  18 */ { id:'oresme', no:18, name:'니콜라 오렘', en:'N. ORESME', title:'분수의 연금술사', elem:'light', tier:'N', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:130,
    desc:'분수 지수와 좌표 그래프를 처음 그린 중세의 사색가', atk:120, hp:1010, spd:73, range:1.97, glyph:'x^½',
    lSkill:{ name:'분수 지수', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'무한급수 연금', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#C25A3A', coat2:'#8A3820', trim:'#F7D9A0', pants:'#553022', boot:'#301A12', cape:'#3E2A4A', cape2:'#241830', style:'swept', beard:'none', acc:'beret', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.22} },
/*  19 */ { id:'stevin', no:19, name:'시몬 스테빈', en:'S. STEVIN', title:'십진법의 개척자', elem:'fire', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'불의 철벽', desc:'피격 시 35% 확률로 반격'}, price:140,
    desc:'소수점을 세상에 처음 세운 네덜란드의 회계 장인', atk:114, hp:1110, spd:68, range:1.4, glyph:'0.1',
    lSkill:{ name:'십진 방패', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'소수점 결계', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#7A3326', coat2:'#521E14', trim:'#E8C878', pants:'#40302A', boot:'#241C18', cape:'#2E4A44', cape2:'#1A2E2A', style:'messy', beard:'short', acc:'none', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  20 */ { id:'recorde', no:20, name:'로버트 레코드', en:'R. RECORDE', title:'등호의 발명가', elem:'fire', tier:'N', role:'지원', passive:{kind:'elem', name:'불의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:150,
    desc:'평행한 두 선으로 등호를 만든 웨일스의 의술사', atk:123, hp:1040, spd:73, range:2.11, glyph:'=',
    lSkill:{ name:'등호 긋기', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'두 선의 평행진', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#A84E2E', coat2:'#722E1C', trim:'#FFC86A', pants:'#4A3428', boot:'#2A1E16', cape:'#6A2030', cape2:'#3E1220', style:'curl', beard:'short', acc:'beret', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.28} },
/*  21 */ { id:'harriot', no:21, name:'토머스 해리엇', en:'T. HARRIOT', title:'대수 기호의 서기', elem:'fire', tier:'N', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:80,
    desc:'부등호와 근의 기호를 정리한 대수 표기의 서기', atk:140, hp:930, spd:75, range:1.45, glyph:'>',
    lSkill:{ name:'부등호 베기', cd:3, power:1.33, type:'burst', desc:'적 1명에게 공격력 133% 폭딜' },
    rSkill:{ name:'근의 사냥', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#9C3B2E', coat2:'#6A2418', trim:'#F2C868', pants:'#3E2C26', boot:'#241A16', cape:'#34405A', cape2:'#1E2636', style:'ponytail', beard:'none', acc:'none', prop:'quill', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.46} },
/*  22 */ { id:'burgi', no:22, name:'요스트 뷔르기', en:'J. BURGI', title:'시계의 계산장인', elem:'fire', tier:'R', role:'약화', passive:{kind:'pierce', name:'불의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'로그를 시계 태엽처럼 감아낸 스위스의 발명가', atk:177, hp:1240, spd:76, range:2.23, glyph:'log',
    lSkill:{ name:'태엽 지연', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'톱니의 시간', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#B04A34', coat2:'#7A3020', trim:'#EAD09A', pants:'#4C2E22', boot:'#2C1A14', cape:'#7A3A28', cape2:'#4C2018', style:'long', beard:'short', acc:'goggles', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.34} },
/*  23 */ { id:'mahavira', no:23, name:'마하비라', en:'MAHAVIRA', title:'인도 산술의 스승', elem:'light', tier:'R', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'빛의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:325,
    desc:'음수의 곱셈 규칙을 처음 밝힌 인도의 산술 스승', atk:175, hp:1230, spd:78, range:1.96, glyph:'−×−',
    lSkill:{ name:'음수 연쇄', cd:3, power:1.28, type:'chain', desc:'적 3명에게 128% 연쇄 피해' },
    rSkill:{ name:'광활한 산술바다', power:1.85, type:'chain', desc:'적 전체에게 185% 연쇄 필살' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#88302C', coat2:'#5A1C1A', trim:'#F5CE7C', pants:'#38241E', boot:'#20130F', cape:'#2A2A44', cape2:'#181A2E', style:'bun', beard:'long', acc:'turban', prop:'orb', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.22} },
/*  24 */ { id:'briggs', no:24, name:'헨리 브릭스', en:'H. BRIGGS', title:'상용로그의 항해사', elem:'fire', tier:'R', role:'지원', passive:{kind:'elem', name:'불의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:350,
    desc:'밑이 10인 로그로 항해를 앞당긴 옥스퍼드의 계산가', atk:167, hp:1300, spd:78, range:2.11, glyph:'log10',
    lSkill:{ name:'상용로그 돛', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'항해 로그', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#A64A28', coat2:'#743016', trim:'#F2C868', pants:'#4E3020', boot:'#2E1C12', cape:'#5E2A3A', cape2:'#3A1626', style:'bald', beard:'short', acc:'none', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  25 */ { id:'mersenne', no:25, name:'마랭 메르센', en:'M. MERSENNE', title:'소수의 사냥꾼', elem:'fire', tier:'R', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:375,
    desc:'2ⁿ−1 소수를 사냥하는 수도원의 정보 수집가', atk:190, hp:1160, spd:79, range:1.45, glyph:'2ⁿ−1',
    lSkill:{ name:'메르센 사냥', cd:3, power:0.75, type:'multihit', hits:2, desc:'적 1명에게 75% × 2연타' },
    rSkill:{ name:'2ⁿ−1 일격', power:2.55, type:'burst', desc:'적 1명에게 255% 필살 · 방어 30% 무시' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#7C2E33', coat2:'#521C21', trim:'#F2C868', pants:'#3A2020', boot:'#241313', cape:'#3C2430', cape2:'#26151C', style:'spiky', beard:'short', acc:'none', prop:'bow', eyeStyle:'sharp', brow:'stern', mouth:'firm', blush:0.28} },
/*  26 */ { id:'demorgan', no:26, name:'드 모르간', en:'A. DE MORGAN', title:'논리의 법관', elem:'fire', tier:'R', role:'약화', passive:{kind:'pierce', name:'불의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:400,
    desc:'드 모르간 법칙으로 집합의 문을 여닫는 논리학자', atk:175, hp:1240, spd:76, range:2.23, glyph:'¬(A∧B)',
    lSkill:{ name:'부정의 법칙', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'드 모르간 판결', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#A6402C', coat2:'#6E2416', trim:'#F2C868', pants:'#4A2418', boot:'#2A140C', cape:'#7A2A20', cape2:'#4A1610', style:'bun', beard:'none', acc:'goggles', prop:'hammer', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.46} },
/*  27 */ { id:'peano', no:27, name:'주세페 페아노', en:'G. PEANO', title:'자연수의 설계자', elem:'fire', tier:'R', role:'지원', passive:{kind:'elem', name:'불의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:250,
    desc:'자연수를 공리 다섯 줄로 세운 이탈리아의 논리학자', atk:173, hp:1280, spd:78, range:2.04, glyph:'S(n)',
    lSkill:{ name:'계승자의 행진', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'공리 다섯줄', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#B5452F', coat2:'#7A2A1C', trim:'#FFD98A', pants:'#4A2A1E', boot:'#2A1810', cape:'#5A1A22', cape2:'#34101A', style:'swept', beard:'stache', acc:'none', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.34} },
/*  28 */ { id:'khayyam', no:28, name:'오마르 하이얌', en:'OMAR KHAYYAM', title:'3차방정식의 시인', elem:'light', tier:'R', role:'약화', passive:{kind:'pierce', name:'빛의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:275,
    desc:'시를 쓰며 3차방정식을 기하로 푼 페르시아의 현자', atk:168, hp:1270, spd:76, range:2.39, glyph:'x³',
    lSkill:{ name:'루바이야트', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'포물선의 시', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#8E3A24', coat2:'#5C2214', trim:'#E6C27A', pants:'#3E241C', boot:'#241410', cape:'#2E3C4A', cape2:'#1A2430', style:'ponytail', beard:'long', acc:'turban', prop:'orb', eyeStyle:'sleepy', brow:'worry', mouth:'small', blush:0.22} },
/*  29 */ { id:'tartaglia', no:29, name:'타르탈리아', en:'TARTAGLIA', title:'3차방정식의 결투사', elem:'fire', tier:'R', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:300,
    desc:'말을 더듬던 결투사, 3차방정식의 비밀을 캐낸 수학자', atk:188, hp:1160, spd:79, range:1.45, glyph:'∛',
    lSkill:{ name:'카르다노의 검', cd:3, power:1.55, type:'burst', desc:'적 1명에게 공격력 155% 폭딜' },
    rSkill:{ name:'3차방정식 일격', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#6E2A3A', coat2:'#481A26', trim:'#F0D9A0', pants:'#3A1E28', boot:'#221016', cape:'#8A2A2A', cape2:'#54161A', style:'wavy', beard:'short', acc:'none', prop:'sword', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  30 */ { id:'aljabr', no:30, name:'알콰리즈미', en:'AL-KHWARIZMI', title:'대수의 아버지', elem:'fire', tier:'SR', role:'지원', passive:{kind:'elem', name:'불의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:750,
    desc:'al-jabr라는 이름으로 대수를 세운 바그다드의 현자', atk:219, hp:1500, spd:84, range:1.97, glyph:'x²',
    lSkill:{ name:'알자브르 정리', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'지혜의 집', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#C25A3A', coat2:'#8A3820', trim:'#F7D9A0', pants:'#553022', boot:'#301A12', cape:'#3E2A4A', cape2:'#241830', style:'swept', beard:'long', acc:'turban', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.28} },
/*  31 */ { id:'diophantus', no:31, name:'디오판토스', en:'DIOPHANTUS', title:'정수방정식의 사냥꾼', elem:'fire', tier:'SR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:800,
    desc:'수수께끼 같은 정수해를 끝까지 쫓는 문제왕', atk:249, hp:1420, spd:85, range:1.57, glyph:'x+y=z',
    lSkill:{ name:'부정방정식', cd:3, power:0.55, type:'multihit', hits:3, desc:'적 1명에게 55% × 3연타' },
    rSkill:{ name:'디오판토스의 수수께끼', power:2.96, type:'burst', desc:'적 1명에게 296% 필살 · 방어 30% 무시' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#7A3326', coat2:'#521E14', trim:'#E8C878', pants:'#40302A', boot:'#241C18', cape:'#2E4A44', cape2:'#1A2E2A', style:'messy', beard:'short', acc:'laurel', prop:'sword', eyeStyle:'sharp', brow:'stern', mouth:'firm', blush:0.46} },
/*  32 */ { id:'napier', no:32, name:'존 네이피어', en:'J. NAPIER', title:'로그의 마법사', elem:'fire', tier:'SR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'불의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:850,
    desc:'곱셈을 덧셈으로 바꿔 세상을 반으로 줄인 마법사', atk:238, hp:1480, spd:84, range:2.04, glyph:'log₂',
    lSkill:{ name:'로그 막대', cd:3, power:1.48, type:'chain', desc:'적 3명에게 148% 연쇄 피해' },
    rSkill:{ name:'네이피어 뼈대', power:2.15, type:'chain', desc:'적 전체에게 215% 연쇄 필살' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#A84E2E', coat2:'#722E1C', trim:'#FFC86A', pants:'#4A3428', boot:'#2A1E16', cape:'#6A2030', cape2:'#3E1220', style:'curl', beard:'long', acc:'wizard', prop:'staff', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  33 */ { id:'galois', no:33, name:'에바리스트 갈루아', en:'É. GALOIS', title:'군론의 혁명가', elem:'light', tier:'SR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'빛의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:900,
    desc:'스무 살에 수학을 뒤집어 놓은 결투의 천재', atk:240, hp:1370, spd:85, range:1.45, glyph:'Gal',
    lSkill:{ name:'군의 작용', cd:3, power:1.8, type:'burst', desc:'적 1명에게 공격력 180% 폭딜' },
    rSkill:{ name:'결투의 아침', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#9C3B2E', coat2:'#6A2418', trim:'#F2C868', pants:'#3E2C26', boot:'#241A16', cape:'#34405A', cape2:'#1E2636', style:'ponytail', beard:'none', acc:'none', prop:'sword', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.22} },
/*  34 */ { id:'cantor', no:34, name:'게오르크 칸토어', en:'G. CANTOR', title:'무한의 지배자', elem:'fire', tier:'SSR', role:'약화', passive:{kind:'pierce', name:'불의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:2000,
    desc:'무한에도 크기가 있음을 증명한 집합론의 창시자', atk:273, hp:1740, spd:86, range:2.23, glyph:'ℵ₀',
    lSkill:{ name:'대각선 논법', cd:3, power:0.24, type:'weaken', desc:'적 전체 방어 −24% (2R) + 90% 피해' },
    rSkill:{ name:'연속체 가설', power:0.4, type:'weaken', desc:'적 전체 공격 −40% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#B04A34', coat2:'#7A3020', trim:'#EAD09A', pants:'#4C2E22', boot:'#2C1A14', cape:'#7A3A28', cape2:'#4C2018', style:'long', beard:'long', acc:'horns', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.4} },
/*  35 */ { id:'turing', no:35, name:'앨런 튜링', en:'A. TURING', title:'기계의 사고자', elem:'fire', tier:'SSR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'불의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:2100,
    desc:'기계가 생각할 수 있는지 처음 물은 컴퓨터의 아버지', atk:305, hp:1680, spd:89, range:1.57, glyph:'Enigma',
    lSkill:{ name:'튜링 기계', cd:3, power:0.44, type:'multihit', hits:4, desc:'적 1명에게 44% × 4연타' },
    rSkill:{ name:'정지 문제', power:3.37, type:'burst', desc:'적 1명에게 337% 필살 · 방어 30% 무시' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#88302C', coat2:'#5A1C1A', trim:'#F5CE7C', pants:'#38241E', boot:'#20130F', cape:'#2A2A44', cape2:'#181A2E', style:'bun', beard:'none', acc:'none', prop:'compass', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  36 */ { id:'angle', no:36, name:'앵글', en:'ANGLE', title:'각도의 수호자', elem:'light', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'빛의 철벽', desc:'피격 시 35% 확률로 반격'}, price:80,
    desc:'각도기의 눈으로 정확히 조준하는 도형의 문지기', atk:112, hp:1070, spd:68, range:1.3, glyph:'∠',
    lSkill:{ name:'예각 베기', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'직각 결계', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#2F6B4A', coat2:'#1D4A32', trim:'#D9B45E', pants:'#2A3A2E', boot:'#17241C', cape:'#7A6A3A', cape2:'#4E4222', style:'bald', beard:'short', acc:'helmet', prop:'spear', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  37 */ { id:'circle', no:37, name:'서클', en:'CIRCLE', title:'원의 수호자', elem:'grass', tier:'N', role:'회복', passive:{kind:'regen', name:'풀의 재생', desc:'매 턴 최대 HP 3% 회복'}, price:90,
    desc:'원주를 따라 돌며 상처를 감싸는 치유의 문지기', atk:116, hp:1030, spd:72, range:2.01, glyph:'○',
    lSkill:{ name:'원호의 축복', cd:3, power:0.19, type:'heal', desc:'가장 위험한 아군 HP 19% 회복' },
    rSkill:{ name:'완전한 원', power:0.28, type:'heal', desc:'아군 전체 HP 28% 회복 · 2R 재생' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#3E7A55', coat2:'#26563A', trim:'#E0C070', pants:'#34402E', boot:'#1C2820', cape:'#2F7A6A', cape2:'#1B4E44', style:'bun', beard:'none', acc:'headband', prop:'orb', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.52} },
/*  38 */ { id:'mirror', no:38, name:'미러', en:'MIRROR', title:'대칭의 수호자', elem:'grass', tier:'N', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:100,
    desc:'거울처럼 똑같은 쌍둥이를 부르는 대칭의 문지기', atk:123, hp:1030, spd:73, range:2.04, glyph:'|',
    lSkill:{ name:'선대칭', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'거울 왕국', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#4E6B45', coat2:'#334A2C', trim:'#D9B45E', pants:'#3A4A2E', boot:'#25301E', cape:'#7A6A3A', cape2:'#4E4222', style:'bun', beard:'none', acc:'none', prop:'fan', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  39 */ { id:'imhotep', no:39, name:'임호테프', en:'IMHOTEP', title:'피라미드의 설계자', elem:'grass', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'풀의 철벽', desc:'피격 시 35% 확률로 반격'}, price:110,
    desc:'삭카라 피라미드를 세운 고대 이집트의 건축가', atk:117, hp:1120, spd:68, range:1.45, glyph:'△',
    lSkill:{ name:'피라미드 방벽', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'삭카라의 계단', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#2C5A46', coat2:'#1A3C2E', trim:'#C9C25A', pants:'#2E3A32', boot:'#1A241E', cape:'#4A5A2E', cape2:'#2E3A1C', style:'swept', beard:'none', acc:'helmet', prop:'hammer', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.22} },
/*  40 */ { id:'ictinus', no:40, name:'이크티노스', en:'ICTINUS', title:'파르테논의 설계자', elem:'grass', tier:'N', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:120,
    desc:'황금비로 신전의 기둥을 세운 아테네의 건축가', atk:126, hp:1000, spd:73, range:1.9, glyph:'1:1.618',
    lSkill:{ name:'황금기둥', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'파르테논의 비례', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#3A6E52', coat2:'#224A36', trim:'#E8D08A', pants:'#2E4234', boot:'#1A2820', cape:'#6A5A2E', cape2:'#443A1C', style:'long', beard:'short', acc:'laurel', prop:'staff', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  41 */ { id:'apollodorus', no:41, name:'아폴로도로스', en:'APOLLODORUS', title:'로마의 건축가', elem:'light', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'빛의 철벽', desc:'피격 시 35% 확률로 반격'}, price:130,
    desc:'판테온의 둥근 천창을 올린 로마의 건축가', atk:112, hp:1090, spd:68, range:1.35, glyph:'⌒',
    lSkill:{ name:'돔 방패', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'판테온의 천창', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#567A48', coat2:'#384E2E', trim:'#D6C078', pants:'#404A32', boot:'#28301E', cape:'#2A5A5A', cape2:'#183C3C', style:'wavy', beard:'short', acc:'helmet', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  42 */ { id:'polykleitos', no:42, name:'폴리클레이토스', en:'POLYKLEITOS', title:'비례의 조각가', elem:'grass', tier:'N', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:140,
    desc:'인체의 비례를 수로 정리한 그리스의 조각가', atk:121, hp:1030, spd:73, range:2.04, glyph:'8:5',
    lSkill:{ name:'비례의 자', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'도리포로스', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#2A5E50', coat2:'#173E34', trim:'#CBB868', pants:'#2C3E3A', boot:'#182622', cape:'#5E6A2E', cape2:'#3A421C', style:'bun', beard:'short', acc:'laurel', prop:'hammer', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  43 */ { id:'theodorus', no:43, name:'테오도로스', en:'THEODORUS', title:'무리수 나선의 학자', elem:'grass', tier:'N', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'풀의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:150,
    desc:'√2부터 √17까지 나선으로 그려낸 기하학자', atk:131, hp:1000, spd:73, range:2.04, glyph:'√17',
    lSkill:{ name:'나선 연쇄', cd:3, power:1.1, type:'chain', desc:'적 3명에게 110% 연쇄 피해' },
    rSkill:{ name:'무리수 소용돌이', power:1.59, type:'chain', desc:'적 전체에게 159% 연쇄 필살' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#46704E', coat2:'#2C4C32', trim:'#E6CE86', pants:'#364632', boot:'#202C1E', cape:'#7A5A3A', cape2:'#4E3820', style:'messy', beard:'short', acc:'none', prop:'wand', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  44 */ { id:'dinostratus', no:44, name:'디노스트라토스', en:'DINOSTRATUS', title:'각의 3등분자', elem:'grass', tier:'N', role:'약화', passive:{kind:'pierce', name:'풀의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:80,
    desc:'히포크라테스의 초승달로 각을 쪼갠 기하학자', atk:127, hp:980, spd:72, range:2.15, glyph:'∠/3',
    lSkill:{ name:'3등분 칼날', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'초승달의 눈', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#35604A', coat2:'#1F4032', trim:'#D2BE6A', pants:'#303C34', boot:'#1C2620', cape:'#3E6A3A', cape2:'#264322', style:'curl', beard:'none', acc:'none', prop:'scythe', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  45 */ { id:'vitruvius', no:45, name:'비트루비우스', en:'VITRUVIUS', title:'건축의 법전', elem:'grass', tier:'R', role:'수호', counter:0.35, passive:{kind:'counter', name:'풀의 철벽', desc:'피격 시 35% 확률로 반격'}, price:300,
    desc:'열 권의 건축서로 비례의 법을 남긴 로마의 건축가', atk:162, hp:1360, spd:71, range:1.35, glyph:'⊞',
    lSkill:{ name:'건축의 법', cd:4, power:0.16, type:'guard', desc:'아군 전체 보호막 16% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'비트루비우스 방벽', power:0.28, type:'guard', desc:'아군 전체 보호막 28% · 받는 피해 −45% (2R)' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#5A7A50', coat2:'#3A5234', trim:'#EEDC9A', pants:'#464E36', boot:'#2C3422', cape:'#2E5A48', cape2:'#1C3A2E', style:'ponytail', beard:'short', acc:'laurel', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  46 */ { id:'brunelleschi', no:46, name:'브루넬레스키', en:'BRUNELLESCHI', title:'돔의 발명가', elem:'light', tier:'R', role:'수호', counter:0.35, passive:{kind:'counter', name:'빛의 철벽', desc:'피격 시 35% 확률로 반격'}, price:325,
    desc:'피렌체의 거대한 돔을 혼자 올려낸 르네상스의 발명가', atk:155, hp:1380, spd:71, range:1.4, glyph:'⌂',
    lSkill:{ name:'이중 돔', cd:4, power:0.16, type:'guard', desc:'아군 전체 보호막 16% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'피렌체의 하늘', power:0.28, type:'guard', desc:'아군 전체 보호막 28% · 받는 피해 −45% (2R)' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#2E6A58', coat2:'#1B4438', trim:'#D9C070', pants:'#2C3E38', boot:'#182620', cape:'#6A4A2E', cape2:'#422C1A', style:'long', beard:'none', acc:'none', prop:'axe', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  47 */ { id:'durer', no:47, name:'뒤러', en:'A. DÜRER', title:'원근법의 화가', elem:'grass', tier:'R', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:350,
    desc:'원근법과 마방진을 한 붓에 담은 독일의 화가', atk:167, hp:1300, spd:78, range:2.11, glyph:'4×4',
    lSkill:{ name:'원근법', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'멜랑콜리아', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#4A6E40', coat2:'#2E4A28', trim:'#E2C87A', pants:'#40462E', boot:'#28301E', cape:'#2A4A5A', cape2:'#18303C', style:'ponytail', beard:'short', acc:'beret', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  48 */ { id:'desargues', no:48, name:'데자르그', en:'G. DESARGUES', title:'사영기하의 개척자', elem:'grass', tier:'R', role:'약화', passive:{kind:'pierce', name:'풀의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:375,
    desc:'평행선이 무한점에서 만난다고 선언한 기하학자', atk:172, hp:1220, spd:76, range:2.15, glyph:'∞',
    lSkill:{ name:'무한점 봉인', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'사영의 정리', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#2F6B4A', coat2:'#1D4A32', trim:'#D9B45E', pants:'#2A3A2E', boot:'#17241C', cape:'#7A6A3A', cape2:'#4E4222', style:'bald', beard:'short', acc:'none', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.34} },
/*  49 */ { id:'poncelet', no:49, name:'폰스레', en:'J.-V. PONCELET', title:'사영의 전사', elem:'grass', tier:'R', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'풀의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:400,
    desc:'전쟁 포로수용소에서 사영기하를 세운 공병 장교', atk:192, hp:1170, spd:79, range:1.51, glyph:'┼',
    lSkill:{ name:'사영 참격', cd:3, power:1.55, type:'burst', desc:'적 1명에게 공격력 155% 폭딜' },
    rSkill:{ name:'무한원선', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#3E7A55', coat2:'#26563A', trim:'#E0C070', pants:'#34402E', boot:'#1C2820', cape:'#2F7A6A', cape2:'#1B4E44', style:'spiky', beard:'none', acc:'helmet', prop:'sword', eyeStyle:'normal', brow:'angry', mouth:'firm', blush:0.22} },
/*  50 */ { id:'monge', no:50, name:'몽주', en:'G. MONGE', title:'화법기하의 창시자', elem:'grass', tier:'R', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:250,
    desc:'입체를 평면에 펼쳐 보는 화법기하의 창시자', atk:173, hp:1280, spd:78, range:2.04, glyph:'▣',
    lSkill:{ name:'정투영', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'3면의 설계', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#4E6B45', coat2:'#334A2C', trim:'#D9B45E', pants:'#3A4A2E', boot:'#25301E', cape:'#7A6A3A', cape2:'#4E4222', style:'bun', beard:'none', acc:'none', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  51 */ { id:'eutocius', no:51, name:'에우토키오스', en:'EUTOCIUS', title:'아르키메데스의 주석가', elem:'light', tier:'R', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'빛의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:275,
    desc:'원뿔곡선과 구의 부피를 이어 붙인 주석가', atk:175, hp:1250, spd:78, range:2.04, glyph:'⊙',
    lSkill:{ name:'구의 연쇄', cd:3, power:1.28, type:'chain', desc:'적 3명에게 128% 연쇄 피해' },
    rSkill:{ name:'아르키메데스의 유산', power:1.85, type:'chain', desc:'적 전체에게 185% 연쇄 필살' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#2C5A46', coat2:'#1A3C2E', trim:'#C9C25A', pants:'#2E3A32', boot:'#1A241E', cape:'#4A5A2E', cape2:'#2E3A1C', style:'swept', beard:'long', acc:'laurel', prop:'staff', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.28} },
/*  52 */ { id:'alhazen', no:52, name:'이븐 알하이삼', en:'IBN AL-HAYTHAM', title:'광학의 기하학자', elem:'grass', tier:'R', role:'약화', passive:{kind:'pierce', name:'풀의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'빛이 눈으로 들어오는 길을 기하로 그린 광학의 아버지', atk:170, hp:1220, spd:76, range:2.15, glyph:'⇄',
    lSkill:{ name:'빛의 굴절', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'어둠의 방', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#3A6E52', coat2:'#224A36', trim:'#E8D08A', pants:'#2E4234', boot:'#1A2820', cape:'#6A5A2E', cape2:'#443A1C', style:'long', beard:'long', acc:'turban', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.46} },
/*  53 */ { id:'apollonius', no:53, name:'아폴로니우스', en:'APOLLONIUS', title:'원뿔곡선의 왕', elem:'grass', tier:'SR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'풀의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:750,
    desc:'타원·포물선·쌍곡선에 이름을 붙인 원뿔곡선의 왕', atk:233, hp:1440, spd:84, range:1.88, glyph:'⊂',
    lSkill:{ name:'원뿔 연쇄', cd:3, power:1.48, type:'chain', desc:'적 3명에게 148% 연쇄 피해' },
    rSkill:{ name:'타원 궤도', power:2.15, type:'chain', desc:'적 전체에게 215% 연쇄 필살' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#567A48', coat2:'#384E2E', trim:'#D6C078', pants:'#404A32', boot:'#28301E', cape:'#2A5A5A', cape2:'#183C3C', style:'wavy', beard:'long', acc:'laurel', prop:'bow', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  54 */ { id:'menelaus', no:54, name:'메넬라오스', en:'MENELAUS', title:'구면의 사냥꾼', elem:'grass', tier:'SR', role:'약화', passive:{kind:'pierce', name:'풀의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:800,
    desc:'구면 위 삼각형의 비를 밝혀낸 기하학자', atk:226, hp:1490, spd:82, range:2.31, glyph:'△/○',
    lSkill:{ name:'구면의 그물', cd:3, power:0.21, type:'weaken', desc:'적 전체 방어 −21% (2R) + 90% 피해' },
    rSkill:{ name:'메넬라오스 정리', power:0.35, type:'weaken', desc:'적 전체 공격 −35% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#2A5E50', coat2:'#173E34', trim:'#CBB868', pants:'#2C3E3A', boot:'#182622', cape:'#5E6A2E', cape2:'#3A421C', style:'bun', beard:'short', acc:'none', prop:'bow', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  55 */ { id:'mobius', no:55, name:'뫼비우스', en:'A. F. MÖBIUS', title:'한쪽 면의 마술사', elem:'grass', tier:'SR', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:850,
    desc:'한쪽 면뿐인 띠를 만들어 위상수학을 연 마술사', atk:224, hp:1540, spd:84, range:2.11, glyph:'∞',
    lSkill:{ name:'한쪽 면', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'뫼비우스 띠', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#46704E', coat2:'#2C4C32', trim:'#E6CE86', pants:'#364632', boot:'#202C1E', cape:'#7A5A3A', cape2:'#4E3820', style:'messy', beard:'none', acc:'none', prop:'wand', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  56 */ { id:'klein', no:56, name:'클라인', en:'F. KLEIN', title:'병 속의 기하학자', elem:'light', tier:'SR', role:'수호', counter:0.35, passive:{kind:'counter', name:'빛의 철벽', desc:'피격 시 35% 확률로 반격'}, price:900,
    desc:'자기 자신 속으로 들어가는 병을 그린 기하학자', atk:200, hp:1590, spd:77, range:1.3, glyph:'◎',
    lSkill:{ name:'클라인 병', cd:4, power:0.19, type:'guard', desc:'아군 전체 보호막 19% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'사영 평면', power:0.32, type:'guard', desc:'아군 전체 보호막 32% · 받는 피해 −45% (2R)' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#35604A', coat2:'#1F4032', trim:'#D2BE6A', pants:'#303C34', boot:'#1C2620', cape:'#3E6A3A', cape2:'#264322', style:'curl', beard:'short', acc:'goggles', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  57 */ { id:'escher', no:57, name:'에셔', en:'M. C. ESCHER', title:'테셀레이션의 화가', elem:'grass', tier:'SR', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:600,
    desc:'도마뱀과 천사로 평면을 가득 채운 착시의 화가', atk:216, hp:1500, spd:84, range:1.97, glyph:'▩',
    lSkill:{ name:'도마뱀 타일', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'무한 계단', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#5A7A50', coat2:'#3A5234', trim:'#EEDC9A', pants:'#464E36', boot:'#2C3422', cape:'#2E5A48', cape2:'#1C3A2E', style:'ponytail', beard:'none', acc:'beret', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  58 */ { id:'hypatia', no:58, name:'히파티아', en:'HYPATIA', title:'별과 도형의 여제', elem:'grass', tier:'SSR', role:'지원', passive:{kind:'elem', name:'풀의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:2100,
    desc:'원뿔곡선과 별의 궤도를 함께 가르친 알렉산드리아의 여제', atk:271, hp:1800, spd:88, range:2.04, glyph:'☉',
    lSkill:{ name:'별의 궤도', cd:3, power:0.21, type:'buff', desc:'아군 전체 공격력 +21% (2R)' },
    rSkill:{ name:'알렉산드리아의 빛', power:0.37, type:'buff', desc:'아군 전체 공격력 +37% (2R) · HP 15% 회복' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#2E6A58', coat2:'#1B4438', trim:'#D9C070', pants:'#2C3E38', boot:'#182620', cape:'#6A4A2E', cape2:'#422C1A', style:'braid', beard:'none', acc:'crown', prop:'orb', eyeStyle:'sparkle', brow:'gentle', mouth:'smile', blush:0.4} },
/*  59 */ { id:'ratio', no:59, name:'레이쇼', en:'RATIO', title:'비율의 수호자', elem:'dark', tier:'N', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:80,
    desc:'비와 비율로 적의 힘을 나눠 갖는 응용의 문지기', atk:120, hp:1000, spd:73, range:1.9, glyph:'3:4',
    lSkill:{ name:'비율 나누기', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'황금비율', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#2B4B7C', coat2:'#1A3256', trim:'#F2C868', pants:'#223A5A', boot:'#14243A', cape:'#3A6A9E', cape2:'#20406A', style:'bob', beard:'none', acc:'none', prop:'fan', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  60 */ { id:'curve', no:60, name:'커브', en:'CURVE', title:'그래프의 수호자', elem:'water', tier:'N', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:90,
    desc:'그래프의 굴곡으로 적의 길을 꺾어 놓는 문지기', atk:124, hp:990, spd:72, range:2.23, glyph:'⌒',
    lSkill:{ name:'꺾은선', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'포물선 함정', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#2E6B8A', coat2:'#1C4860', trim:'#BFE0F0', pants:'#24445A', boot:'#142A38', cape:'#2A7AA8', cape2:'#164E70', style:'bald', beard:'full', acc:'none', prop:'bow', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  61 */ { id:'chance', no:61, name:'찬스', en:'CHANCE', title:'확률의 수호자', elem:'water', tier:'N', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'물의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:100,
    desc:'주사위의 눈으로 한 방을 노리는 확률의 문지기', atk:138, hp:960, spd:75, range:1.57, glyph:'1/6',
    lSkill:{ name:'주사위 일격', cd:3, power:0.75, type:'multihit', hits:2, desc:'적 1명에게 75% × 2연타' },
    rSkill:{ name:'6의 눈', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#3A5C8E', coat2:'#243C62', trim:'#E8D9A8', pants:'#2A4058', boot:'#18263A', cape:'#5A3A7A', cape2:'#34204A', style:'twintail', beard:'none', acc:'beret', prop:'orb', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.46} },
/*  62 */ { id:'ctesibius', no:62, name:'크테시비우스', en:'CTESIBIUS', title:'압축 공기의 발명가', elem:'water', tier:'N', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:110,
    desc:'물시계와 공기 펌프를 만든 알렉산드리아의 발명가', atk:124, hp:1040, spd:73, range:2.11, glyph:'pV',
    lSkill:{ name:'공기 압축', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'물시계 태엽', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#245E76', coat2:'#143E50', trim:'#CFE6F2', pants:'#1E4050', boot:'#102630', cape:'#2A5A8E', cape2:'#183C62', style:'bun', beard:'short', acc:'goggles', prop:'hammer', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.28} },
/*  63 */ { id:'hooke', no:63, name:'로버트 훅', en:'R. HOOKE', title:'용수철의 발견자', elem:'water', tier:'N', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'물의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:120,
    desc:'용수철 하나로 힘과 늘어남의 관계를 밝힌 실험가', atk:134, hp:960, spd:73, range:1.8, glyph:'F=−kx',
    lSkill:{ name:'용수철 튕기', cd:3, power:1.1, type:'chain', desc:'적 3명에게 110% 연쇄 피해' },
    rSkill:{ name:'훅의 법칙', power:1.59, type:'chain', desc:'적 전체에게 159% 연쇄 필살' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#465A8A', coat2:'#2C3C60', trim:'#DCE6F6', pants:'#303E56', boot:'#1C2638', cape:'#2E6A6A', cape2:'#1A4444', style:'swept', beard:'none', acc:'none', prop:'wand', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.46} },
/*  64 */ { id:'foucault', no:64, name:'레옹 푸코', en:'L. FOUCAULT', title:'진자의 증명자', elem:'dark', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'어둠의 철벽', desc:'피격 시 35% 확률로 반격'}, price:130,
    desc:'지구가 돈다는 것을 진자 하나로 보여준 물리학자', atk:112, hp:1090, spd:68, range:1.35, glyph:'T',
    lSkill:{ name:'진자 방패', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'푸코의 진자', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#2A4A6A', coat2:'#182E46', trim:'#E4CE9E', pants:'#22384E', boot:'#12222E', cape:'#6A3A5A', cape2:'#401E34', style:'swept', beard:'short', acc:'none', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.34} },
/*  65 */ { id:'boyle', no:65, name:'로버트 보일', en:'R. BOYLE', title:'기체의 법칙', elem:'water', tier:'N', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:140,
    desc:'진공 펌프로 기체의 법칙을 세운 화학자', atk:124, hp:1010, spd:72, range:2.31, glyph:'PV=k',
    lSkill:{ name:'진공 펌프', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'보일의 법칙', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#34688E', coat2:'#1E4862', trim:'#C8DDF0', pants:'#28465E', boot:'#162E3E', cape:'#2E4A7A', cape2:'#1A2E4E', style:'wavy', beard:'none', acc:'goggles', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  66 */ { id:'joule', no:66, name:'제임스 줄', en:'J. JOULE', title:'열의 계산자', elem:'water', tier:'N', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'물의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:150,
    desc:'열과 일이 같음을 숫자로 보여준 물리학자', atk:138, hp:970, spd:75, range:1.63, glyph:'J',
    lSkill:{ name:'열량 강타', cd:3, power:1.33, type:'burst', desc:'적 1명에게 공격력 133% 폭딜' },
    rSkill:{ name:'줄의 실험', power:2.19, type:'burst', desc:'적 1명에게 219% 필살 · 방어 30% 무시' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#3E4E78', coat2:'#26304E', trim:'#E9DDB8', pants:'#2E3A52', boot:'#1C2436', cape:'#4A6AA8', cape2:'#2C4478', style:'ponytail', beard:'none', acc:'none', prop:'hammer', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  67 */ { id:'roentgen', no:67, name:'뢴트겐', en:'W. RÖNTGEN', title:'투시의 발견자', elem:'water', tier:'N', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:80,
    desc:'X선으로 뼈를 비춰 세상을 놀라게 한 물리학자', atk:127, hp:980, spd:72, range:2.15, glyph:'X',
    lSkill:{ name:'X선 투시', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'뢴트겐 촬영', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#265672', coat2:'#14384E', trim:'#D2E4EE', pants:'#1E3A4A', boot:'#10242E', cape:'#2E6A5A', cape2:'#1A4034', style:'messy', beard:'stache', acc:'goggles', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.28} },
/*  68 */ { id:'bayes', no:68, name:'토마스 베이즈', en:'T. BAYES', title:'확률의 역추적자', elem:'water', tier:'R', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'결과에서 원인을 거꾸로 계산한 목사', atk:177, hp:1240, spd:76, range:2.23, glyph:'P(A|B)',
    lSkill:{ name:'사후 확률', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'베이즈 역추적', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#2C5E8E', coat2:'#1A3C62', trim:'#E0D2A8', pants:'#22405C', boot:'#142636', cape:'#5A4A8A', cape2:'#342A58', style:'curl', beard:'short', acc:'none', prop:'book', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.46} },
/*  69 */ { id:'ampere', no:69, name:'앙드레마리 앙페르', en:'A.-M. AMPÈRE', title:'전류의 항해사', elem:'dark', tier:'R', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'어둠의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:325,
    desc:'전류가 흐르는 길을 수식으로 그린 물리학자', atk:175, hp:1230, spd:78, range:1.96, glyph:'∮',
    lSkill:{ name:'전류 연쇄', cd:3, power:1.28, type:'chain', desc:'적 3명에게 128% 연쇄 피해' },
    rSkill:{ name:'앙페르의 법칙', power:1.06, type:'aoe', desc:'적 전체에게 공격력 106% 동시 광역 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#38527A', coat2:'#22344E', trim:'#C9D8EC', pants:'#2A3A4E', boot:'#182230', cape:'#2A4A6A', cape2:'#16304A', style:'ponytail', beard:'short', acc:'none', prop:'staff', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  70 */ { id:'faraday', no:70, name:'마이클 패러데이', en:'M. FARADAY', title:'전자기의 실험가', elem:'water', tier:'R', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:350,
    desc:'책을 다 읽지 못한 실험 천재, 전자기를 열다', atk:167, hp:1300, spd:78, range:2.11, glyph:'⟳',
    lSkill:{ name:'유도 전류', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'전자기 회전', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#2E6A7A', coat2:'#1A4450', trim:'#D8E8F0', pants:'#22424C', boot:'#12262E', cape:'#3A5A9E', cape2:'#20406A', style:'long', beard:'none', acc:'none', prop:'compass', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.22} },
/*  71 */ { id:'watt', no:71, name:'제임스 와트', en:'J. WATT', title:'증기기관의 손', elem:'water', tier:'R', role:'수호', counter:0.35, passive:{kind:'counter', name:'물의 철벽', desc:'피격 시 35% 확률로 반격'}, price:375,
    desc:'증기기관을 두 배 빠르게 만든 발명가', atk:158, hp:1340, spd:71, range:1.3, glyph:'hp',
    lSkill:{ name:'증기 방벽', cd:4, power:0.16, type:'guard', desc:'아군 전체 보호막 16% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'마력 폭발', power:0.28, type:'guard', desc:'아군 전체 보호막 28% · 받는 피해 −45% (2R)' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#2B4B7C', coat2:'#1A3256', trim:'#F2C868', pants:'#223A5A', boot:'#14243A', cape:'#3A6A9E', cape2:'#20406A', style:'long', beard:'none', acc:'goggles', prop:'hammer', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.4} },
/*  72 */ { id:'tesla', no:72, name:'니콜라 테슬라', en:'N. TESLA', title:'교류의 마법사', elem:'water', tier:'R', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'물의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:400,
    desc:'교류 전동기로 세상을 밝힌 발명가', atk:192, hp:1170, spd:79, range:1.51, glyph:'⚡',
    lSkill:{ name:'교류 방전', cd:3, power:0.55, type:'multihit', hits:3, desc:'적 1명에게 55% × 3연타' },
    rSkill:{ name:'테슬라 코일', power:2.55, type:'burst', desc:'적 1명에게 255% 필살 · 방어 30% 무시' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#2E6B8A', coat2:'#1C4860', trim:'#BFE0F0', pants:'#24445A', boot:'#142A38', cape:'#2A7AA8', cape2:'#164E70', style:'bald', beard:'stache', acc:'none', prop:'wand', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  73 */ { id:'bell', no:73, name:'알렉산더 그레이엄 벨', en:'A. G. BELL', title:'소리의 전달자', elem:'water', tier:'R', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:250,
    desc:'목소리를 전선에 실어 보낸 발명가', atk:173, hp:1280, spd:78, range:2.04, glyph:'~',
    lSkill:{ name:'음성 증폭', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'전화 연결', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#3A5C8E', coat2:'#243C62', trim:'#E8D9A8', pants:'#2A4058', boot:'#18263A', cape:'#5A3A7A', cape2:'#34204A', style:'spiky', beard:'short', acc:'none', prop:'staff', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  74 */ { id:'edison', no:74, name:'토머스 에디슨', en:'T. EDISON', title:'천 번의 실험', elem:'dark', tier:'R', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'어둠의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:275,
    desc:'실패를 천 번 견디고 전구를 밝힌 발명왕', atk:186, hp:1210, spd:79, range:1.63, glyph:'1%',
    lSkill:{ name:'백열 필라멘트', cd:3, power:1.55, type:'burst', desc:'적 1명에게 공격력 155% 폭딜' },
    rSkill:{ name:'천 번의 실험', power:2.55, type:'burst', desc:'적 1명에게 255% 필살 · 방어 30% 무시' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#245E76', coat2:'#143E50', trim:'#CFE6F2', pants:'#1E4050', boot:'#102630', cape:'#2A5A8E', cape2:'#183C62', style:'bun', beard:'none', acc:'none', prop:'hammer', eyeStyle:'sharp', brow:'stern', mouth:'firm', blush:0.34} },
/*  75 */ { id:'guericke', no:75, name:'오토 폰 게리케', en:'O. VON GUERICKE', title:'진공의 지배자', elem:'water', tier:'R', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'마데부르크 반구로 진공의 힘을 보여준 시장', atk:170, hp:1220, spd:76, range:2.15, glyph:'∅',
    lSkill:{ name:'진공 흡입', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'반구의 봉인', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#465A8A', coat2:'#2C3C60', trim:'#DCE6F6', pants:'#303E56', boot:'#1C2638', cape:'#2E6A6A', cape2:'#1A4444', style:'swept', beard:'long', acc:'none', prop:'shield', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  76 */ { id:'bernoulli', no:76, name:'야코프 베르누이', en:'J. BERNOULLI', title:'확률의 항해사', elem:'water', tier:'SR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'물의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:750,
    desc:'큰 수의 법칙을 항해로 증명한 베르누이', atk:233, hp:1440, spd:84, range:1.88, glyph:'B(n,p)',
    lSkill:{ name:'큰 수의 법칙', cd:3, power:1.48, type:'chain', desc:'적 3명에게 148% 연쇄 피해' },
    rSkill:{ name:'베르누이 시행', power:1.06, type:'aoe', desc:'적 전체에게 공격력 106% 동시 광역 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#2A4A6A', coat2:'#182E46', trim:'#E4CE9E', pants:'#22384E', boot:'#12222E', cape:'#6A3A5A', cape2:'#401E34', style:'swept', beard:'short', acc:'none', prop:'bow', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.4} },
/*  77 */ { id:'laplace', no:77, name:'피에르시몽 라플라스', en:'P.-S. LAPLACE', title:'확률의 예언자', elem:'water', tier:'SR', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:800,
    desc:'모든 것을 확률로 계산한 천체역학자', atk:226, hp:1490, spd:82, range:2.31, glyph:'Δ',
    lSkill:{ name:'라플라스 악마', cd:3, power:0.21, type:'weaken', desc:'적 전체 방어 −21% (2R) + 90% 피해' },
    rSkill:{ name:'천체 확률', power:0.35, type:'weaken', desc:'적 전체 공격 −35% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#34688E', coat2:'#1E4862', trim:'#C8DDF0', pants:'#28465E', boot:'#162E3E', cape:'#2E4A7A', cape2:'#1A2E4E', style:'wavy', beard:'none', acc:'laurel', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.28} },
/*  78 */ { id:'poincare', no:78, name:'앙리 푸앵카레', en:'H. POINCARÉ', title:'위상의 예언자', elem:'water', tier:'SR', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:850,
    desc:'세계가 공이라면 끈은 풀린다, 푸앵카레 추측', atk:224, hp:1540, spd:84, range:2.11, glyph:'S³',
    lSkill:{ name:'위상 변형', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'푸앵카레 추측', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#3E4E78', coat2:'#26304E', trim:'#E9DDB8', pants:'#2E3A52', boot:'#1C2436', cape:'#4A6AA8', cape2:'#2C4478', style:'ponytail', beard:'stache', acc:'none', prop:'wand', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  79 */ { id:'leibniz', no:79, name:'고트프리트 라이프니츠', en:'G. LEIBNIZ', title:'미적분의 공동 창시자', elem:'dark', tier:'SSR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'어둠의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:1900,
    desc:'dy/dx를 처음 적어 미적분을 세운 공동 창시자', atk:281, hp:1680, spd:88, range:1.8, glyph:'dy/dx',
    lSkill:{ name:'미분 연쇄', cd:3, power:1.69, type:'chain', desc:'적 3명에게 169% 연쇄 피해' },
    rSkill:{ name:'무한소 공격', power:2.44, type:'chain', desc:'적 전체에게 244% 연쇄 필살' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#265672', coat2:'#14384E', trim:'#D2E4EE', pants:'#1E3A4A', boot:'#10242E', cape:'#2E6A5A', cape2:'#1A4034', style:'messy', beard:'long', acc:'wizard', prop:'quill', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  80 */ { id:'fourier', no:80, name:'조제프 푸리에', en:'J. FOURIER', title:'파동의 분해자', elem:'water', tier:'SSR', role:'약화', passive:{kind:'pierce', name:'물의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:2000,
    desc:'모든 파동을 사인파로 쪼개 버린 수학자', atk:273, hp:1740, spd:86, range:2.23, glyph:'∫e^-iωt',
    lSkill:{ name:'푸리에 분해', cd:3, power:0.24, type:'weaken', desc:'적 전체 방어 −24% (2R) + 90% 피해' },
    rSkill:{ name:'열의 파동', power:0.4, type:'weaken', desc:'적 전체 공격 −40% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#2C5E8E', coat2:'#1A3C62', trim:'#E0D2A8', pants:'#22405C', boot:'#142636', cape:'#5A4A8A', cape2:'#342A58', style:'curl', beard:'none', acc:'none', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  81 */ { id:'shannon', no:81, name:'클로드 섀넌', en:'C. SHANNON', title:'정보의 설계자', elem:'water', tier:'SSR', role:'지원', passive:{kind:'elem', name:'물의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:2100,
    desc:'비트로 정보를 재단한 정보이론의 아버지', atk:271, hp:1800, spd:88, range:2.04, glyph:'H=−Σp log p',
    lSkill:{ name:'비트 압축', cd:3, power:0.21, type:'buff', desc:'아군 전체 공격력 +21% (2R)' },
    rSkill:{ name:'섀넌 용량', power:0.37, type:'buff', desc:'아군 전체 공격력 +37% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#38527A', coat2:'#22344E', trim:'#C9D8EC', pants:'#2A3A4E', boot:'#182230', cape:'#2A4A6A', cape2:'#16304A', style:'ponytail', beard:'none', acc:'none', prop:'compass', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  82 */ { id:'anaximander', no:82, name:'아낙시만드로스', en:'ANAXIMANDER', title:'무한의 첫 질문', elem:'light', tier:'N', role:'약화', passive:{kind:'pierce', name:'빛의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:80,
    desc:'만물의 근원을 무한으로 본 첫 철학자', atk:122, hp:980, spd:72, range:2.15, glyph:'∞',
    lSkill:{ name:'아페이론', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'무한의 근원', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#4A3A78', coat2:'#2E2350', trim:'#E8C868', pants:'#3A2E5A', boot:'#241C38', cape:'#6A3A8A', cape2:'#40205A', style:'long', beard:'long', acc:'laurel', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.4} },
/*  83 */ { id:'zeno', no:83, name:'제논', en:'ZENO', title:'역설의 사냥꾼', elem:'light', tier:'N', role:'약화', passive:{kind:'pierce', name:'빛의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:90,
    desc:'아킬레우스와 거북이로 시간을 멈춘 논리학자', atk:124, hp:990, spd:72, range:2.23, glyph:'1/2+1/4+…',
    lSkill:{ name:'거북이의 역설', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'화살의 정지', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#5A3E7A', coat2:'#3A2652', trim:'#F2C868', pants:'#45305E', boot:'#2A1C3A', cape:'#8A5AA8', cape2:'#5E3680', style:'swept', beard:'short', acc:'hood', prop:'bow', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.28} },
/*  84 */ { id:'eudoxus', no:84, name:'에우독소스', en:'EUDOXUS', title:'비례의 천문학자', elem:'dark', tier:'N', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:100,
    desc:'소진법으로 원뿔의 부피를 잰 천문학자', atk:123, hp:1030, spd:73, range:2.04, glyph:'◐',
    lSkill:{ name:'소진법', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'황도 12궁', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#3E3A6E', coat2:'#262448', trim:'#D9C2F0', pants:'#34305A', boot:'#1E1C36', cape:'#5A4A9E', cape2:'#342A62', style:'bald', beard:'short', acc:'laurel', prop:'orb', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  85 */ { id:'hipparchus', no:85, name:'히파르코스', en:'HIPPARCHUS', title:'별의 지도자', elem:'dark', tier:'N', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'어둠의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:110,
    desc:'삼각법의 첫 표를 만든 별의 지도자', atk:132, hp:1000, spd:73, range:2.04, glyph:'sin θ',
    lSkill:{ name:'현의 표', cd:3, power:1.1, type:'chain', desc:'적 3명에게 110% 연쇄 피해' },
    rSkill:{ name:'별자리 연쇄', power:1.59, type:'chain', desc:'적 전체에게 159% 연쇄 필살' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#5E3A6A', coat2:'#3C2244', trim:'#EBD9A0', pants:'#4A3054', boot:'#2C1C32', cape:'#7A3A7A', cape2:'#4A2048', style:'spiky', beard:'none', acc:'none', prop:'bow', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/*  86 */ { id:'ptolemy', no:86, name:'프톨레마이오스', en:'PTOLEMY', title:'천동설의 왕', elem:'dark', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'어둠의 철벽', desc:'피격 시 35% 확률로 반격'}, price:120,
    desc:'천동설의 대정리로 하늘을 정리한 천문학자', atk:118, hp:1070, spd:68, range:1.3, glyph:'⊕',
    lSkill:{ name:'주전원 방패', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'알마게스트', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#44306A', coat2:'#2A1E46', trim:'#DCE0F2', pants:'#3A2C56', boot:'#221A38', cape:'#6A5AA8', cape2:'#403670', style:'bun', beard:'long', acc:'crown', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.22} },
/*  87 */ { id:'biruni', no:87, name:'알비루니', en:'AL-BIRUNI', title:'지구의 측정자', elem:'light', tier:'N', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:130,
    desc:'산 하나로 지구 둘레를 잰 천문학자', atk:120, hp:1010, spd:73, range:1.97, glyph:'R⊕',
    lSkill:{ name:'지평선 측량', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'지구 둘레', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#3A4478', coat2:'#242C52', trim:'#F0DCA8', pants:'#303A62', boot:'#1C2240', cape:'#7A4A8A', cape2:'#4A2A58', style:'swept', beard:'long', acc:'turban', prop:'orb', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  88 */ { id:'zhangheng', no:88, name:'장형', en:'ZHANG HENG', title:'혼천의의 발명가', elem:'light', tier:'N', role:'수호', counter:0.35, passive:{kind:'counter', name:'빛의 철벽', desc:'피격 시 35% 확률로 반격'}, price:140,
    desc:'땅의 흔들림을 감지한 혼천의를 만든 후한의 학자', atk:114, hp:1110, spd:68, range:1.4, glyph:'地',
    lSkill:{ name:'혼천의', cd:4, power:0.14, type:'guard', desc:'아군 전체 보호막 14% · 받는 피해 −30% (1R)' },
    rSkill:{ name:'지동의 북', power:0.24, type:'guard', desc:'아군 전체 보호막 24% · 받는 피해 −45% (2R)' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#503A8A', coat2:'#32245E', trim:'#E4D0A0', pants:'#423468', boot:'#281E42', cape:'#5A3A9E', cape2:'#342060', style:'bun', beard:'long', acc:'turban', prop:'shield', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/*  89 */ { id:'shenkuo', no:89, name:'심괄', en:'SHEN KUO', title:'몽계필담의 학자', elem:'dark', tier:'N', role:'약화', passive:{kind:'pierce', name:'어둠의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:150,
    desc:'자기편각과 소수 분수를 기록한 송의 학자', atk:125, hp:1020, spd:72, range:2.39, glyph:'∠N',
    lSkill:{ name:'자기편각', cd:3, power:0.15, type:'weaken', desc:'적 전체 방어 −15% (2R) + 90% 피해' },
    rSkill:{ name:'몽계필담', power:0.26, type:'weaken', desc:'적 전체 공격 −26% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#4E3A62', coat2:'#30223E', trim:'#E8D8B0', pants:'#3C2E4E', boot:'#241A30', cape:'#8A5A6A', cape2:'#5A3444', style:'wavy', beard:'long', acc:'turban', prop:'book', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.46} },
/*  90 */ { id:'pappus', no:90, name:'파푸스', en:'PAPPUS', title:'도형의 정리꾼', elem:'dark', tier:'N', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:80,
    desc:'파푸스 정리로 회전체를 계산한 기하학자', atk:124, hp:1000, spd:73, range:1.9, glyph:'⟲',
    lSkill:{ name:'파푸스 정리', cd:3, power:0.14, type:'buff', desc:'아군 전체 공격력 +14% (2R)' },
    rSkill:{ name:'회전체의 비밀', power:0.24, type:'buff', desc:'아군 전체 공격력 +24% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#3E2E5E', coat2:'#241A3E', trim:'#D6C8F2', pants:'#34284E', boot:'#201634', cape:'#6A4A9E', cape2:'#3E2A62', style:'long', beard:'short', acc:'none', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.34} },
/*  91 */ { id:'thales', no:91, name:'탈레스', en:'THALES', title:'그림자의 측량자', elem:'dark', tier:'R', role:'약화', passive:{kind:'pierce', name:'어둠의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'그림자로 피라미드의 높이를 잰 최초의 수학자', atk:177, hp:1240, spd:76, range:2.23, glyph:'◺',
    lSkill:{ name:'그림자 측량', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'탈레스의 정리', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#5A4482', coat2:'#3A2C58', trim:'#F2DCA8', pants:'#463666', boot:'#2A2040', cape:'#7A5AA8', cape2:'#4E3870', style:'messy', beard:'long', acc:'laurel', prop:'staff', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.22} },
/*  92 */ { id:'plato', no:92, name:'플라톤', en:'PLATO', title:'이데아의 설계자', elem:'light', tier:'R', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:325,
    desc:'정다면체로 우주를 설명한 아카데미아의 스승', atk:165, hp:1280, spd:78, range:2.04, glyph:'✦',
    lSkill:{ name:'이데아', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'정다면체의 방', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#454A7E', coat2:'#2A2E54', trim:'#E0D8F4', pants:'#343C64', boot:'#1E2242', cape:'#6A3A6A', cape2:'#40203E', style:'curl', beard:'long', acc:'laurel', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/*  93 */ { id:'fibonacci', no:93, name:'피보나치', en:'FIBONACCI', title:'황금 나선의 항해자', elem:'light', tier:'R', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'빛의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:350,
    desc:'토끼 문제 하나로 수열을 남긴 피사의 상인', atk:177, hp:1250, spd:78, range:2.04, glyph:'1,1,2,3,5',
    lSkill:{ name:'토끼 수열', cd:3, power:1.28, type:'chain', desc:'적 3명에게 128% 연쇄 피해' },
    rSkill:{ name:'황금 나선', power:1.06, type:'aoe', desc:'적 전체에게 공격력 106% 동시 광역 피해' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#553A72', coat2:'#36244A', trim:'#EFD8A0', pants:'#44305C', boot:'#2A1C38', cape:'#5E5AA0', cape2:'#383470', style:'ponytail', beard:'none', acc:'beret', prop:'quill', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.28} },
/*  94 */ { id:'jangyeongsil', no:94, name:'장영실', en:'JANG YEONG-SIL', title:'조선의 발명가', elem:'dark', tier:'R', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:375,
    desc:'자격루와 측우기를 만든 조선의 발명가', atk:169, hp:1240, spd:78, range:1.9, glyph:'⏳',
    lSkill:{ name:'자격루', cd:3, power:0.16, type:'buff', desc:'아군 전체 공격력 +16% (2R)' },
    rSkill:{ name:'측우기', power:0.28, type:'buff', desc:'아군 전체 공격력 +28% (2R) · HP 15% 회복' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#4A3A78', coat2:'#2E2350', trim:'#E8C868', pants:'#3A2E5A', boot:'#241C38', cape:'#6A3A8A', cape2:'#40205A', style:'long', beard:'short', acc:'headband', prop:'hammer', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.46} },
/*  95 */ { id:'lavoisier', no:95, name:'라부아지에', en:'A. LAVOISIER', title:'질량의 법칙', elem:'dark', tier:'R', role:'약화', passive:{kind:'pierce', name:'어둠의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:400,
    desc:'질량 보존의 법칙을 세운 근대 화학의 아버지', atk:175, hp:1240, spd:76, range:2.23, glyph:'O₂',
    lSkill:{ name:'질량 보존', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'산소의 발견', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#5A3C2A', hairD:'#382315', eye:'#2B2431', coat:'#5A3E7A', coat2:'#3A2652', trim:'#F2C868', pants:'#45305E', boot:'#2A1C3A', cape:'#8A5AA8', cape2:'#5E3680', style:'swept', beard:'none', acc:'none', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.34} },
/*  96 */ { id:'bohr', no:96, name:'닐스 보어', en:'N. BOHR', title:'원자의 궤도', elem:'dark', tier:'R', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'어둠의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:250,
    desc:'전자의 궤도를 그려낸 양자물리학자', atk:184, hp:1230, spd:78, range:1.96, glyph:'⚛',
    lSkill:{ name:'전자 궤도', cd:3, power:1.28, type:'chain', desc:'적 3명에게 128% 연쇄 피해' },
    rSkill:{ name:'보어 모형', power:1.85, type:'chain', desc:'적 전체에게 185% 연쇄 필살' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#C9C3B6', hairD:'#948E80', eye:'#2B2431', coat:'#3E3A6E', coat2:'#262448', trim:'#D9C2F0', pants:'#34305A', boot:'#1E1C36', cape:'#5A4A9E', cape2:'#342A62', style:'bald', beard:'goatee', acc:'none', prop:'orb', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.22} },
/*  97 */ { id:'schrodinger', no:97, name:'슈뢰딩거', en:'E. SCHRÖDINGER', title:'파동의 고양이', elem:'light', tier:'R', role:'약화', passive:{kind:'pierce', name:'빛의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:275,
    desc:'고양이를 상자에 넣은 파동방정식의 주인', atk:168, hp:1270, spd:76, range:2.39, glyph:'ψ',
    lSkill:{ name:'중첩 상태', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'슈뢰딩거의 고양이', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#F7F2E7', hairD:'#C9BFA6', eye:'#2B2431', coat:'#5E3A6A', coat2:'#3C2244', trim:'#EBD9A0', pants:'#4A3054', boot:'#2C1C32', cape:'#7A3A7A', cape2:'#4A2048', style:'spiky', beard:'none', acc:'none', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.4} },
/*  98 */ { id:'heisenberg', no:98, name:'하이젠베르크', en:'W. HEISENBERG', title:'불확정의 왕자', elem:'light', tier:'R', role:'약화', passive:{kind:'pierce', name:'빛의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:300,
    desc:'위치와 운동량을 동시에 알 수 없다고 선언한 물리학자', atk:170, hp:1220, spd:76, range:2.15, glyph:'ΔxΔp',
    lSkill:{ name:'불확정성', cd:3, power:0.18, type:'weaken', desc:'적 전체 방어 −18% (2R) + 90% 피해' },
    rSkill:{ name:'불확정성 원리', power:0.3, type:'weaken', desc:'적 전체 공격 −30% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#4B3228', hairD:'#2E1C15', eye:'#2B2431', coat:'#44306A', coat2:'#2A1E46', trim:'#DCE0F2', pants:'#3A2C56', boot:'#221A38', cape:'#6A5AA8', cape2:'#403670', style:'bun', beard:'none', acc:'none', prop:'wand', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.28} },
/*  99 */ { id:'galileo', no:99, name:'갈릴레오', en:'GALILEO', title:'낙하의 실험가', elem:'dark', tier:'SR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'어둠의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:750,
    desc:'피사의 사탑에서 낙하를 잰 근대 과학의 아버지', atk:246, hp:1400, spd:85, range:1.51, glyph:'g',
    lSkill:{ name:'낙하 실험', cd:3, power:0.44, type:'multihit', hits:4, desc:'적 1명에게 44% × 4연타' },
    rSkill:{ name:'관성의 법칙', power:2.96, type:'burst', desc:'적 1명에게 296% 필살 · 방어 30% 무시' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#6B4A32', hairD:'#43291A', eye:'#2B2431', coat:'#3A4478', coat2:'#242C52', trim:'#F0DCA8', pants:'#303A62', boot:'#1C2240', cape:'#7A4A8A', cape2:'#4A2A58', style:'swept', beard:'short', acc:'none', prop:'orb', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.46} },
/* 100 */ { id:'copernicus', no:100, name:'코페르니쿠스', en:'COPERNICUS', title:'태양의 중심', elem:'dark', tier:'SR', role:'약화', passive:{kind:'pierce', name:'어둠의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:800,
    desc:'지구를 태양 주위로 돌려놓은 천문학자', atk:226, hp:1490, spd:82, range:2.31, glyph:'☉',
    lSkill:{ name:'지동설', cd:3, power:0.21, type:'weaken', desc:'적 전체 방어 −21% (2R) + 90% 피해' },
    rSkill:{ name:'태양 중심', power:0.35, type:'weaken', desc:'적 전체 공격 −35% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#D8D2C4', hairD:'#A79F8C', eye:'#2B2431', coat:'#503A8A', coat2:'#32245E', trim:'#E4D0A0', pants:'#423468', boot:'#281E42', cape:'#5A3A9E', cape2:'#342060', style:'bun', beard:'long', acc:'laurel', prop:'orb', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.34} },
/* 101 */ { id:'curie', no:101, name:'마리 퀴리', en:'M. CURIE', title:'라듐의 여왕', elem:'dark', tier:'SR', role:'폭딜', counter:0.25, passive:{kind:'kill', name:'어둠의 파괴', desc:'적을 쓰러뜨리면 게이지 +25'}, price:850,
    desc:'방사능을 캐내 두 번의 노벨상을 받은 여왕', atk:252, hp:1440, spd:85, range:1.63, glyph:'Ra',
    lSkill:{ name:'라듐 방사', cd:3, power:1.8, type:'burst', desc:'적 1명에게 공격력 180% 폭딜' },
    rSkill:{ name:'폴로늄 붕괴', power:0.98, type:'aoe', desc:'적 전체에게 공격력 98% 동시 광역 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#7A3A24', hairD:'#4E2214', eye:'#2B2431', coat:'#4E3A62', coat2:'#30223E', trim:'#E8D8B0', pants:'#3C2E4E', boot:'#241A30', cape:'#8A5A6A', cape2:'#5A3444', style:'bun', beard:'none', acc:'none', prop:'wand', eyeStyle:'normal', brow:'stern', mouth:'firm', blush:0.28} },
/* 102 */ { id:'mendel', no:102, name:'그레고르 멘델', en:'G. MENDEL', title:'유전의 수도사', elem:'light', tier:'SR', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:900,
    desc:'완두콩을 세어 유전 법칙을 찾아낸 수도사', atk:214, hp:1470, spd:84, range:1.9, glyph:'3:1',
    lSkill:{ name:'우성 열성', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'유전의 정원', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#D9AE84', skinD:'#BC8A5E', hair:'#8A2A2A', hairD:'#5A1616', eye:'#2B2431', coat:'#3E2E5E', coat2:'#241A3E', trim:'#D6C8F2', pants:'#34284E', boot:'#201634', cape:'#6A4A9E', cape2:'#3E2A62', style:'long', beard:'short', acc:'none', prop:'book', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.4} },
/* 103 */ { id:'choiseokjeong', no:103, name:'최석정', en:'CHOI SEOK-JEONG', title:'조선의 마방진', elem:'light', tier:'SR', role:'지원', passive:{kind:'elem', name:'빛의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:600,
    desc:'9차 마방진을 만들어 낸 조선의 수학자', atk:216, hp:1500, spd:84, range:1.97, glyph:'九宮',
    lSkill:{ name:'마방진', cd:3, power:0.19, type:'buff', desc:'아군 전체 공격력 +19% (2R)' },
    rSkill:{ name:'구수략', power:0.32, type:'buff', desc:'아군 전체 공격력 +32% (2R) · HP 15% 회복' },
    look:{skin:'#FBF0E0', skinD:'#E6D2BA', hair:'#2A2430', hairD:'#161119', eye:'#2B2431', coat:'#5A4482', coat2:'#3A2C58', trim:'#F2DCA8', pants:'#463666', boot:'#2A2040', cape:'#7A5AA8', cape2:'#4E3870', style:'bun', beard:'long', acc:'headband', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.28} },
/* 104 */ { id:'noether', no:104, name:'에미 뇌터', en:'E. NOETHER', title:'대칭의 어머니', elem:'dark', tier:'SSR', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:2100,
    desc:'대칭과 보존법칙을 잇는 정리를 세운 수학자', atk:271, hp:1800, spd:88, range:2.04, glyph:'∂L/∂q̇',
    lSkill:{ name:'뇌터 정리', cd:3, power:0.21, type:'buff', desc:'아군 전체 공격력 +21% (2R)' },
    rSkill:{ name:'대칭의 어머니', power:0.37, type:'buff', desc:'아군 전체 공격력 +37% (2R) · HP 15% 회복' },
    look:{skin:'#EBC49C', skinD:'#CE9C72', hair:'#E8C86A', hairD:'#B8933C', eye:'#2B2431', coat:'#454A7E', coat2:'#2A2E54', trim:'#E0D8F4', pants:'#343C64', boot:'#1E2242', cape:'#6A3A6A', cape2:'#40203E', style:'ponytail', beard:'none', acc:'none', prop:'orb', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.52} },
/* 105 */ { id:'kepler', no:105, name:'요하네스 케플러', en:'J. KEPLER', title:'행성의 궤도', elem:'dark', tier:'SSR', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'어둠의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:2200,
    desc:'행성이 타원으로 돈다는 것을 밝힌 천문학자', atk:291, hp:1760, spd:88, range:2.04, glyph:'◯→',
    lSkill:{ name:'타원 궤도', cd:3, power:1.69, type:'chain', desc:'적 3명에게 169% 연쇄 피해' },
    rSkill:{ name:'케플러의 법칙', power:2.44, type:'chain', desc:'적 전체에게 244% 연쇄 필살' },
    look:{skin:'#8A5A3A', skinD:'#6A3E24', hair:'#2E4A48', hairD:'#1A2E2C', eye:'#2B2431', coat:'#553A72', coat2:'#36244A', trim:'#EFD8A0', pants:'#44305C', boot:'#2A1C38', cape:'#5E5AA0', cape2:'#383470', style:'ponytail', beard:'short', acc:'none', prop:'orb', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.34} },
/* 106 */ { id:'davinci', no:106, name:'레오나르도 다 빈치', en:'LEONARDO DA VINCI', title:'르네상스의 만능인', elem:'dark', tier:'SSR', role:'지원', passive:{kind:'elem', name:'어둠의 공명', desc:'오원소 조화 발동 시 공격력 +8%'}, price:1500,
    desc:'인체 비례와 기계를 모두 그린 르네상스의 천재', atk:277, hp:1750, spd:88, range:1.9, glyph:'✎',
    lSkill:{ name:'비트루비안 맨', cd:3, power:0.21, type:'buff', desc:'아군 전체 공격력 +21% (2R)' },
    rSkill:{ name:'르네상스의 손', power:0.37, type:'buff', desc:'아군 전체 공격력 +37% (2R) · HP 15% 회복' },
    look:{skin:'#F3D2B2', skinD:'#DDA982', hair:'#22304A', hairD:'#131E30', eye:'#2B2431', coat:'#4A3A78', coat2:'#2E2350', trim:'#E8C868', pants:'#3A2E5A', boot:'#241C38', cape:'#6A3A8A', cape2:'#40205A', style:'long', beard:'long', acc:'beret', prop:'quill', eyeStyle:'wide', brow:'gentle', mouth:'smile', blush:0.22} },
/* 107 */ { id:'ramanujan', no:107, name:'라마누잔', en:'S. RAMANUJAN', title:'무한급수의 신탁', elem:'light', tier:'MYTHIC', role:'연쇄', counter:0.3, passive:{kind:'chain', name:'빛의 연격', desc:'연쇄·연타 스킬 사용 시 치명타 +20%'}, price:4300,
    desc:'신에게 받은 공식으로 무한급수를 쏟아낸 인도의 천재', atk:348, hp:1980, spd:92, range:1.88, glyph:'Σ1/n²=π²/6',
    lSkill:{ name:'라마누잔 합', cd:3, power:1.95, type:'chain', desc:'적 3명에게 195% 연쇄 피해' },
    rSkill:{ name:'무한급수 신탁', power:2.81, type:'chain', desc:'적 전체에게 281% 연쇄 필살' },
    look:{skin:'#B77F52', skinD:'#95613A', hair:'#EEF4FD', hairD:'#B8C9E0', eye:'#2B2431', coat:'#5A3E7A', coat2:'#3A2652', trim:'#F2C868', pants:'#45305E', boot:'#2A1C3A', cape:'#8A5AA8', cape2:'#5E3680', style:'swept', beard:'none', acc:'none', prop:'orb', eyeStyle:'normal', brow:'easy', mouth:'smirk', blush:0.4} },
/* 108 */ { id:'aristotle', no:108, name:'아리스토텔레스', en:'ARISTOTLE', title:'논리학의 시조', elem:'dark', tier:'MYTHIC', role:'약화', passive:{kind:'pierce', name:'어둠의 균열', desc:'스킬 피해가 적 방어 10%를 무시'}, price:4600,
    desc:'삼단논법으로 세상의 이치를 세운 논리학의 시조', atk:339, hp:2060, spd:90, range:2.31, glyph:'∴',
    lSkill:{ name:'삼단논법', cd:3, power:0.27, type:'weaken', desc:'적 전체 방어 −27% (2R) + 90% 피해' },
    rSkill:{ name:'형이상학', power:0.46, type:'weaken', desc:'적 전체 공격 −46% · 방어 −20% (2R) + 200% 피해' },
    look:{skin:'#F9DCC0', skinD:'#E6B492', hair:'#4A2A44', hairD:'#2A1526', eye:'#2B2431', coat:'#3E3A6E', coat2:'#262448', trim:'#D9C2F0', pants:'#34305A', boot:'#1E1C36', cape:'#5A4A9E', cape2:'#342A62', style:'bald', beard:'long', acc:'laurel', prop:'book', eyeStyle:'narrow', brow:'worry', mouth:'small', blush:0.28} },
];

/* =====================================================================
   GNS · 108명 공용 영웅 엔진  (heroes-108.js)
   - window.GNS_HEROES_108 : 108명 데이터 (5속성 · 불22 물22 풀22 빛21 어둠21)
   - window.getHero108SVG(id, opts) : 모듈형 2.5등신 SD 캐릭터 SVG
   - window.GNS_SHARED : 보유·강화 API (학생별 지갑 gns-wallet.js · 폴백 gns_shared_v1)
   battle / defense / pet / shop 이 같은 파일을 함께 쓴다.
   ===================================================================== */
(function(){
'use strict';

/* ===================== 계열 · 등급 표 ===================== */
const ELEM = {
  fire : {key:'fire',  ko:'불',   icon:'🔥', color:'#FF7A4C', color2:'#E8452F'},
  water: {key:'water', ko:'물',   icon:'💧', color:'#4FB8FF', color2:'#2E6BE0'},
  grass: {key:'grass', ko:'풀',   icon:'🌿', color:'#37C98F', color2:'#159E6B'},
  light: {key:'light', ko:'빛',   icon:'✨', color:'#FFD76B', color2:'#D19A18'},
  dark : {key:'dark',  ko:'어둠', icon:'🌑', color:'#A98BFF', color2:'#5B3CC4'}
};
const ELEM_ORDER = ['fire','water','grass','light','dark'];
/* 상성표 — 가위바위보(불>풀>물>불) + 반대 상성(빛↔어둠) */
const ELEM_BEATS = {fire:'grass', grass:'water', water:'fire', light:'dark', dark:'light'};
const ELEM_ADV = 1.3, ELEM_DIS = 0.8;
function elemMult(atkEl, defEl){
  if(!atkEl || !defEl || atkEl === defEl) return 1;
  if(ELEM_BEATS[atkEl] === defEl) return ELEM_ADV;   /* 유리 (빛↔어둠은 양쪽 모두 유리) */
  if(ELEM_BEATS[defEl] === atkEl) return ELEM_DIS;   /* 불리 */
  return 1;
}
const TIER = {
  N     : {key:'N',     ko:'일반', rank:0, color:'#9AA6B2', color2:'#5E6B78', aura:'rgba(154,166,178,.34)'},
  R     : {key:'R',     ko:'희귀', rank:1, color:'#4FB8FF', color2:'#2E6BE0', aura:'rgba(79,184,255,.34)'},
  SR    : {key:'SR',    ko:'영웅', rank:2, color:'#B07CFF', color2:'#7C3CE0', aura:'rgba(176,124,255,.36)'},
  SSR   : {key:'SSR',   ko:'전설', rank:3, color:'#FFC24B', color2:'#D08A16', aura:'rgba(255,194,75,.40)'},
  MYTHIC: {key:'MYTHIC',ko:'신화', rank:4, color:'#FF5E8A', color2:'#C4244F', aura:'rgba(255,94,138,.42)'}
};
const TIER_ORDER = ['N','R','SR','SSR','MYTHIC'];

/* ===================== 얼굴 · 머리 모듈 ===================== */
const EYE_K = {
  normal : {rx:3.55, ry:5.05, cy:50.3},
  narrow : {rx:3.20, ry:4.20, cy:50.3},
  wide   : {rx:3.85, ry:5.95, cy:50.3},
  sharp  : {rx:3.35, ry:5.30, cy:50.2},
  sleepy : {rx:3.30, ry:3.60, cy:52.0},
  sparkle: {rx:3.80, ry:5.55, cy:50.3}
};
const BROW_D = {
  gentle : ['M42.8 40.6 Q48.8 37.2 54.8 40.6', 'M65.2 40.6 Q71.2 37.2 77.2 40.6'],
  stern  : ['M42.4 38.2 L54.8 41.6',           'M65.2 41.6 L77.6 38.2'],
  easy   : ['M43.0 39.2 Q48.8 36.2 54.6 39.5', 'M65.4 39.5 Q71.2 36.2 77.0 39.2'],
  playful: ['M42.6 38.6 Q48.8 35.4 55.0 39.0', 'M65.0 41.4 Q71.2 39.4 77.4 41.8'],
  worry  : ['M42.4 42.0 Q48.6 39.0 54.8 37.6', 'M65.2 37.6 Q71.4 39.0 77.6 42.0'],
  angry  : ['M42.0 37.4 L55.2 42.6',           'M64.8 42.6 L78.0 37.4']
};
const MOUTH_D = {
  smile : 'M56 64.0 q4 3.6 8 0',
  soft  : 'M57.4 64.4 q2.6 2.6 5.2 0',
  firm  : 'M56.8 64.9 h6.4',
  smirk : 'M56.2 64.8 q4.6 2.6 8 -1.2',
  small : 'M58.2 64.6 q1.8 1.6 3.6 0',
  open  : 'M56.6 63.8 q3.4 6.2 6.8 0 Z'
};
const OL = '#3A2A34';

/* 머리카락 12종 — hairBack(뒤) / hairFront(앞) / hairSide(옆) */
function hairSet(style, hc, hd){
  const sideLock = (x, dir) => `
    <path d="M${x} 33 C${x + dir*3} 44 ${x + dir*2} 56 ${x + dir*1} 64 C${x - dir*3} 58 ${x - dir*4} 45 ${x} 33Z"
      fill="${hc}" stroke="${hd}" stroke-width="1.2"/>`;
  const R_ = {back:'', front:'', side:''};
  switch(style){
    case 'spiky':
      R_.back = `<path d="M31 44 C28 24 42 14 60 14 C78 14 92 24 89 44 C86 36 82 31 76 28 C74 33 70 36 65 36 C62 36 60 35 58 33 C56 35 54 36 51 36 C46 36 42 33 40 28 C34 31 33 36 31 44Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <path d="M32 22 L26 12 L38 16 L34 6 L46 14 L47 4 L57 13 L62 3 L70 13 L80 5 L78 16 L90 12 L84 23" fill="${hc}" stroke="${hd}" stroke-width="1.2" stroke-linejoin="round"/>`;
      R_.front = `<path d="M33 42 C33 30 42 24 50 24 C48 30 46 33 41 35 C44 37 48 37 51 35 C49 40 46 43 41 44 C36 44 34 44 33 42Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <path d="M60 20 C68 22 74 28 77 36 C73 32 69 30 65 29 C67 33 68 36 67 39 C64 35 61 33 57 32 C59 28 60 24 60 20Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = sideLock(31,-1) + sideLock(89,1);
      break;
    case 'curl':
      R_.back = `<path d="M30 46 C26 24 41 13 60 13 C79 13 94 24 90 46 C88 54 84 58 80 58 C82 50 80 42 76 37 C70 40 64 41 60 41 C56 41 50 40 44 37 C40 42 38 50 40 58 C36 58 32 54 30 46Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <circle cx="31" cy="34" r="7" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <circle cx="89" cy="34" r="7" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.front = `<path d="M35 38 C34 28 40 22 47 21 C44 27 43 31 44 35 C47 31 51 28 55 27 C53 31 53 35 54 38 C58 33 63 30 68 29 C70 33 70 37 69 40 C64 38 58 38 54 40 C49 42 43 42 40 40 C37 40 36 40 35 38Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = `<circle cx="33" cy="45" r="7.5" fill="${hc}" stroke="${hd}" stroke-width="1.1"/><circle cx="87" cy="45" r="7.5" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      break;
    case 'swept':
      R_.back = `<path d="M30 44 C28 24 43 13 60 13 C77 13 92 24 90 44 C87 36 82 30 75 27 C68 31 62 32 55 30 C49 29 44 31 40 36 C36 38 32 40 30 44Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M32 40 C34 27 45 20 58 20 C73 20 84 27 88 39 C83 33 76 30 70 31 C61 33 53 38 47 44 C42 45 37 44 35 42 C33 42 32 41 32 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <path d="M35 38 C42 28 54 23 66 24 C58 27 50 32 44 39Z" fill="#fff" opacity=".18"/>`;
      R_.side = sideLock(32,-1) + sideLock(88,1);
      break;
    case 'long':
      R_.back = `<path d="M29 48 C26 24 42 12 60 12 C78 12 94 24 91 48 C93 66 94 84 90 96 C86 92 84 86 83 80 C82 88 80 94 76 99 C73 92 73 86 74 80 C70 86 66 90 60 92 C54 90 50 86 46 80 C47 86 47 92 44 99 C40 94 38 88 37 80 C36 86 34 92 30 96 C26 84 27 66 29 48Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M32 40 C33 27 44 20 60 20 C76 20 87 27 88 40 C84 34 79 31 74 31 C66 31 62 35 60 39 C58 35 54 31 46 31 C41 31 36 34 32 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <path d="M59 20 C64 26 66 32 66 39 C64 36 62 34 60 33 C61 29 60 24 59 20Z" fill="${hd}" opacity=".55"/>`;
      R_.side = sideLock(30,-1) + sideLock(90,1) + sideLock(35,-1) + sideLock(85,1);
      break;
    case 'wavy':
      R_.back = `<path d="M29 48 C26 24 42 12 60 12 C78 12 94 24 91 48 C94 62 92 78 86 88 C83 82 82 76 83 70 C79 78 74 84 68 86 C66 80 67 74 70 68 C64 74 58 76 52 74 C55 80 54 86 50 90 C45 84 43 77 44 70 C40 76 38 83 40 90 C32 82 26 66 29 48Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M32 41 C33 27 44 19 60 19 C76 19 87 27 88 41 C83 35 78 33 73 33 C66 33 63 37 60 41 C57 37 54 33 47 33 C42 33 36 35 32 41Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = `<path d="M30 34 C24 46 24 62 29 74 C33 66 33 52 34 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <path d="M90 34 C96 46 96 62 91 74 C87 66 87 52 86 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      break;
    case 'bald':
      R_.back = '';
      R_.front = '';
      R_.side = `<path d="M31 42 C28 48 28 56 31 62 C34 55 34 48 34 42Z" fill="${hc}" stroke="${hd}" stroke-width="1"/>
        <path d="M89 42 C92 48 92 56 89 62 C86 55 86 48 86 42Z" fill="${hc}" stroke="${hd}" stroke-width="1"/>`;
      break;
    case 'messy':
      R_.back = `<path d="M30 45 C27 23 42 12 60 12 C78 12 93 23 90 45 C87 36 83 31 77 28 C72 32 66 33 60 32 C54 33 48 32 43 28 C37 31 33 36 30 45Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M31 42 C30 28 43 19 59 19 C75 19 88 28 89 42 C84 35 79 32 74 32 C70 34 67 36 64 39 C65 34 64 30 62 26 C58 32 54 36 49 38 C50 33 49 29 47 26 C43 31 36 36 31 42Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>
        <path d="M57 13 C58 7 62 4 68 4 C64 7 63 11 63 15Z" fill="${hc}" stroke="${hd}" stroke-width="1"/>`;
      R_.side = sideLock(31,-1) + sideLock(89,1);
      break;
    case 'bun':
      R_.back = `<path d="M31 44 C28 24 43 14 60 14 C77 14 92 24 89 44 C85 37 81 32 75 29 C70 33 65 34 60 33 C55 34 50 33 45 29 C39 32 34 37 31 44Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <circle cx="60" cy="9.5" r="9" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <path d="M53 7 C55 3 65 3 67 7" fill="none" stroke="${hd}" stroke-width="1.1"/>`;
      R_.front = `<path d="M33 40 C34 27 45 20 60 20 C75 20 86 27 87 40 C82 33 77 30 70 30 C63 30 61 34 60 38 C59 34 57 30 50 30 C43 30 38 33 33 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = sideLock(30,-1) + sideLock(90,1);
      break;
    case 'ponytail':
      R_.back = `<path d="M30 45 C27 24 42 13 60 13 C78 13 93 24 90 45 C86 36 81 31 76 30 C71 34 66 35 60 34 C54 35 49 34 44 30 C38 33 33 37 30 45Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <path d="M86 30 C100 36 106 52 101 68 C98 78 92 84 86 86 C92 74 94 58 88 44 C85 38 84 33 86 30Z" fill="${hc}" stroke="${hd}" stroke-width="1.2"/>`;
      R_.front = `<path d="M32 41 C33 27 44 20 60 20 C76 20 87 27 88 41 C83 34 78 31 72 31 C65 32 62 36 60 40 C58 36 55 32 48 31 C42 31 36 34 32 41Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = `<ellipse cx="88" cy="32" rx="4.6" ry="3.2" fill="${hd}" opacity=".8"/>` + sideLock(30,-1);
      break;
    case 'braid':
      R_.back = `<path d="M30 46 C27 24 42 13 60 13 C78 13 93 24 90 46 C86 37 81 32 76 30 C71 34 66 35 60 34 C54 35 49 34 44 30 C38 33 33 38 30 46Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M32 40 C33 26 44 19 60 19 C76 19 87 26 88 40 C83 33 77 30 70 30 C64 30 62 34 60 38 C58 34 56 30 50 30 C43 30 37 33 32 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = `<g fill="${hc}" stroke="${hd}" stroke-width="1.1">
          <ellipse cx="28.5" cy="52" rx="4.6" ry="5.4"/><ellipse cx="27.2" cy="62" rx="4.2" ry="5.0"/><ellipse cx="26.4" cy="71.5" rx="3.6" ry="4.4"/>
          <ellipse cx="91.5" cy="52" rx="4.6" ry="5.4"/><ellipse cx="92.8" cy="62" rx="4.2" ry="5.0"/><ellipse cx="93.6" cy="71.5" rx="3.6" ry="4.4"/>
        </g>`;
      break;
    case 'bob':
      R_.back = `<path d="M28 52 C25 24 42 12 60 12 C78 12 95 24 92 52 C92 62 91 70 89 76 C86 74 85 68 85 62 C82 68 78 72 73 74 C74 68 74 64 73 60 C68 66 64 68 60 68 C56 68 52 66 47 60 C46 64 46 68 47 74 C42 72 38 68 35 62 C35 68 34 74 31 76 C29 70 28 62 28 52Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M31 40 C32 25 45 18 60 18 C75 18 88 25 89 40 C85 34 80 31 74 31 C68 32 63 35 60 40 C57 35 52 32 46 31 C40 31 35 34 31 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = '';
      break;
    case 'twintail':
      R_.back = `<path d="M30 45 C27 24 42 13 60 13 C78 13 93 24 90 45 C86 36 81 31 76 30 C71 34 66 35 60 34 C54 35 49 34 44 30 C38 33 33 37 30 45Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
        <path d="M30 32 C16 38 10 54 15 70 C18 79 24 85 30 87 C24 75 22 59 28 45 C30 39 32 34 30 32Z" fill="${hc}" stroke="${hd}" stroke-width="1.2"/>
        <path d="M90 32 C104 38 110 54 105 70 C102 79 96 85 90 87 C96 75 98 59 92 45 C90 39 88 34 90 32Z" fill="${hc}" stroke="${hd}" stroke-width="1.2"/>`;
      R_.front = `<path d="M32 40 C33 26 44 19 60 19 C76 19 87 26 88 40 C83 33 77 30 70 30 C64 30 62 34 60 38 C58 34 56 30 50 30 C43 30 37 33 32 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = `<ellipse cx="30" cy="33" rx="4.4" ry="3.1" fill="${hd}" opacity=".8"/><ellipse cx="90" cy="33" rx="4.4" ry="3.1" fill="${hd}" opacity=".8"/>`;
      break;
    default:
      R_.back = `<path d="M30 44 C28 24 43 13 60 13 C77 13 92 24 90 44 C87 36 82 30 75 27 C68 31 62 32 55 30 C49 29 44 31 40 36 C36 38 32 40 30 44Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>`;
      R_.front = `<path d="M32 40 C34 27 45 20 58 20 C73 20 84 27 88 39 C83 33 76 30 70 31 C61 33 53 38 47 44 C42 45 37 44 35 42 C33 42 32 41 32 40Z" fill="${hc}" stroke="${hd}" stroke-width="1.1"/>`;
      R_.side = sideLock(32,-1) + sideLock(88,1);
  }
  return R_;
}

/* 모자·관 10종 */
function accSet(kind, L){
  const trim = L.trim, OLx = OL;
  switch(kind){
    case 'crown':
      return `<path d="M41 19 L44.5 9 L52 15 L60 6 L68 15 L75.5 9 L79 19Z" fill="${trim}" stroke="#8A5F16" stroke-width="1.3" stroke-linejoin="round"/>
        <rect x="40" y="17.5" width="40" height="4" rx="2" fill="#FFE9A8" stroke="#8A5F16" stroke-width="1"/>
        <circle cx="60" cy="7" r="2.6" fill="#FFF6D2" stroke="#8A5F16" stroke-width=".9"/>`;
    case 'laurel':
      return `<path d="M34 34 C30 24 38 14 48 12" fill="none" stroke="#C9A44A" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M86 34 C90 24 82 14 72 12" fill="none" stroke="#C9A44A" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M35 30 l-5 -3 M34 24 l-5 -2 M37 18 l-3 -4 M41 14 l-2 -4" stroke="#8FB35A" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M85 30 l5 -3 M86 24 l5 -2 M83 18 l3 -4 M79 14 l2 -4" stroke="#8FB35A" stroke-width="2.4" stroke-linecap="round"/>`;
    case 'headband':
      return `<path d="M34 34 C44 27 76 27 86 34" fill="none" stroke="${trim}" stroke-width="4" stroke-linecap="round"/>
        <path d="M84 33 l8 -5 l1 5 l-6 3Z" fill="${trim}" stroke="#8A5F16" stroke-width=".9"/>`;
    case 'wizard':
      return `<path d="M30 23 C36 13 48 3 60 0 C72 3 84 13 90 23 Z" fill="${L.coat}" stroke="${OLx}" stroke-width="1.3" stroke-linejoin="round"/>
        <path d="M40 23 C44 14 51 7 58 3" fill="none" stroke="${L.coat2}" stroke-width="2" opacity=".7"/>
        <rect x="26" y="20" width="68" height="7" rx="3.5" fill="${trim}" stroke="${OLx}" stroke-width="1.2"/>
        <path d="M60 0 C62 5 65 9 69 12" fill="none" stroke="${L.coat2}" stroke-width="1.5" opacity=".55"/>
        <circle cx="60" cy="12" r="2.1" fill="#FFF0B8" stroke="#8A5F16" stroke-width=".8"/>`;
    case 'hood':
      return `<path d="M28 52 C24 22 42 8 60 8 C78 8 96 22 92 52 C88 44 86 36 80 30 C74 34 67 36 60 36 C53 36 46 34 40 30 C34 36 32 44 28 52Z" fill="${L.cape}" stroke="${L.cape2}" stroke-width="1.5"/>
        <path d="M31 46 C34 30 46 22 60 22 C74 22 86 30 89 46" fill="none" stroke="${L.cape2}" stroke-width="1.2" opacity=".7"/>`;
    case 'goggles':
      return `<path d="M31 33 C42 28 78 28 89 33" fill="none" stroke="${OLx}" stroke-width="3.4" stroke-linecap="round"/>
        <circle cx="48" cy="33" r="7.2" fill="#BFE6FF" stroke="${OLx}" stroke-width="2"/>
        <circle cx="72" cy="33" r="7.2" fill="#BFE6FF" stroke="${OLx}" stroke-width="2"/>
        <path d="M45 30 a4 4 0 0 1 5 0" fill="none" stroke="#fff" stroke-width="1.6" opacity=".85"/>
        <path d="M56 33 h8" stroke="${OLx}" stroke-width="2"/>
        <circle cx="41" cy="33" r="1.6" fill="${trim}"/><circle cx="79" cy="33" r="1.6" fill="${trim}"/>`;
    case 'helmet':
      return `<path d="M32 40 C30 20 44 10 60 10 C76 10 90 20 88 40 C82 32 72 28 60 28 C48 28 38 32 32 40Z" fill="${L.coat}" stroke="${OLx}" stroke-width="1.5"/>
        <path d="M60 12 L60 30" stroke="${trim}" stroke-width="3"/>
        <path d="M52 12 C56 6 64 6 68 12" fill="${trim}" stroke="#8A5F16" stroke-width="1.1"/>
        <path d="M35 32 C42 26 78 26 85 32" fill="none" stroke="${trim}" stroke-width="2" opacity=".9"/>`;
    case 'beret':
      return `<path d="M34 26 C36 12 50 6 64 8 C78 10 88 18 86 26 C76 22 60 20 48 22 C42 23 37 24 34 26Z" fill="${L.cape}" stroke="${L.cape2}" stroke-width="1.4"/>
        <path d="M34 26 C48 31 74 31 86 26" fill="none" stroke="${L.cape2}" stroke-width="1.6"/>
        <circle cx="66" cy="6" r="2.4" fill="${trim}" stroke="${OLx}" stroke-width=".9"/>`;
    case 'turban':
      return `<path d="M31 40 C29 17 44 5 60 5 C76 5 91 17 89 40 C85 33 79 29 71 27 C63 25 55 27 47 29 C40 31 34 35 31 40Z" fill="${L.coat2}" stroke="${OLx}" stroke-width="1.4"/>
        <path d="M32 33 C44 22 76 22 88 33" fill="none" stroke="${trim}" stroke-width="3" stroke-linecap="round"/>
        <path d="M34 38 C47 28 73 28 86 38" fill="none" stroke="${trim}" stroke-width="2" opacity=".85"/>
        <path d="M40 23 C50 15 70 15 80 23" fill="none" stroke="${trim}" stroke-width="1.6" opacity=".6"/>
        <path d="M31 40 C26 49 25 58 28 65 C33 60 34 50 35 43Z" fill="${L.coat2}" stroke="${OLx}" stroke-width="1.1"/>
        <circle cx="60" cy="19" r="4.2" fill="${trim}" stroke="#8A5F16" stroke-width="1"/>
        <circle cx="60" cy="19" r="1.7" fill="#FFF6D2"/>`;
    case 'horns':
      return `<path d="M38 24 C31 17 29 9 32 2 C36 9 42 13 46 18Z" fill="${L.trim}" stroke="#8A5F16" stroke-width="1.2"/>
        <path d="M82 24 C89 17 91 9 88 2 C84 9 78 13 74 18Z" fill="${L.trim}" stroke="#8A5F16" stroke-width="1.2"/>
        <path d="M40 30 C48 24 72 24 80 30" fill="none" stroke="${L.trim}" stroke-width="3" stroke-linecap="round"/>`;
    default:
      return '';
  }
}

/* 무기·소품 14종 (오른손 x≈92, y≈100) */
function propSet(kind, L, uid, a, glyph){
  const G = glyph || '';
  const trim = L.trim, OLx = OL;
  const orb = (cx, cy, r) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#orb-${uid})" stroke="${trim}" stroke-width="1.4"/>`;
  switch(kind){
    case 'staff':
      return `<g transform="translate(96,100) rotate(10)">
        <rect x="-2.4" y="-62" width="4.8" height="68" rx="2.4" fill="#8A5A33" stroke="${OLx}" stroke-width="1.1"/>
        ${orb(0,-64,10.5)}
        <circle cx="0" cy="-64" r="15" fill="none" stroke="${trim}" stroke-width="1" opacity=".5"/>
        <text x="0" y="-60" text-anchor="middle" font-family="ui-monospace,monospace" font-size="9" font-weight="900" fill="#3A2609">${G}</text>
      </g>`;
    case 'sword':
      return `<g transform="translate(94,104) rotate(24)">
        <path d="M-2 4 L-2 -44 L0 -56 L2 -44 L2 4Z" fill="#E8EEF8" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M0 -52 L0 2" stroke="#fff" stroke-width=".9" opacity=".8"/>
        <rect x="-7" y="2" width="14" height="4" rx="2" fill="${trim}" stroke="${OLx}" stroke-width="1"/>
        <rect x="-2" y="6" width="4" height="12" rx="2" fill="#5A3A24" stroke="${OLx}" stroke-width="1"/>
      </g>`;
    case 'orb':
      return `<g transform="translate(92,92)">
        ${orb(0,-16,9)}
        <circle cx="-2.5" cy="-19" r="2.6" fill="#fff" opacity=".8"/>
        <path d="M-9 0 C-4 -6 4 -6 9 0" fill="none" stroke="${L.skinD}" stroke-width="1.2" opacity=".5"/>
      </g>`;
    case 'shield':
      return `<g transform="translate(28,100)">
        <path d="M0 -16 C8 -12 14 -12 18 -14 C18 2 12 12 0 18 C-12 12 -18 2 -18 -14 C-14 -12 -8 -12 0 -16Z" fill="${trim}" stroke="${OLx}" stroke-width="1.4"/>
        <path d="M0 -11 C5 -9 9 -9 12 -10 C12 1 8 8 0 12 C-8 8 -12 1 -12 -10 C-9 -9 -5 -9 0 -11Z" fill="${L.coat}" stroke="${OLx}" stroke-width="1"/>
        <text x="0" y="4" text-anchor="middle" font-family="ui-monospace,monospace" font-size="9" font-weight="900" fill="${trim}">${G}</text>
      </g>`;
    case 'spear':
      return `<g transform="translate(96,104) rotate(8)">
        <rect x="-2" y="-66" width="4" height="74" rx="2" fill="#7A4E2C" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M0 -66 L-6 -56 L0 -78 L6 -56Z" fill="#DDE6F2" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M-7 -50 h14" stroke="${trim}" stroke-width="3"/>
      </g>`;
    case 'book':
      return `<g transform="translate(88,104) rotate(-8)">
        <rect x="-13" y="-20" width="26" height="30" rx="3" fill="#F7EEDC" stroke="${OLx}" stroke-width="1.3"/>
        <rect x="-13" y="-20" width="7" height="30" rx="3" fill="${L.coat2}" stroke="${OLx}" stroke-width="1"/>
        <path d="M-3 -12 h12 M-3 -6 h12 M-3 0 h8" stroke="#B8A98E" stroke-width="1.4" stroke-linecap="round"/>
      </g>`;
    case 'fan':
      return `<g transform="translate(90,98) rotate(16)">
        <path d="M0 8 L-16 -22 A30 30 0 0 1 16 -22 Z" fill="${trim}" stroke="${OLx}" stroke-width="1.2"/>
        <path d="M0 8 L-16 -22 M0 8 L-8 -24 M0 8 L0 -25 M0 8 L8 -24 M0 8 L16 -22" stroke="${OLx}" stroke-width=".8" opacity=".5"/>
        <circle cx="0" cy="9" r="2.4" fill="#8A5F16"/>
      </g>`;
    case 'quill':
      return `<g transform="translate(92,100) rotate(-18)">
        <path d="M0 10 C2 -8 6 -24 16 -38 C12 -20 10 -4 6 10Z" fill="#F7F2E4" stroke="#A79A80" stroke-width="1.2"/>
        <path d="M2 8 L14 -34" stroke="#A79A80" stroke-width="1"/>
        <circle cx="1" cy="12" r="2.4" fill="${trim}" stroke="${OLx}" stroke-width=".8"/>
      </g>`;
    case 'bow':
      return `<g transform="translate(90,100) rotate(6)">
        <path d="M0 -34 C13 -20 13 20 0 34" fill="none" stroke="#8A5A33" stroke-width="3" stroke-linecap="round"/>
        <path d="M0 -34 C-6 -18 -6 18 0 34" fill="none" stroke="#E8E2D2" stroke-width="1.1"/>
        <path d="M-14 0 h34" stroke="${trim}" stroke-width="1.6"/>
        <path d="M20 0 L28 -3 L28 3Z" fill="#DDE6F2" stroke="${OLx}" stroke-width=".9"/>
      </g>`;
    case 'axe':
      return `<g transform="translate(94,104) rotate(14)">
        <rect x="-2.2" y="-52" width="4.4" height="60" rx="2" fill="#6A4522" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M0 -50 C14 -46 20 -34 18 -24 C10 -30 2 -30 -2 -26Z" fill="#D9E2EE" stroke="${OLx}" stroke-width="1.2"/>
        <path d="M0 -50 C-14 -46 -20 -34 -18 -24 C-10 -30 -2 -30 2 -26Z" fill="#C3CEDD" stroke="${OLx}" stroke-width="1.2"/>
        <circle cx="0" cy="-30" r="2.6" fill="${trim}" stroke="${OLx}" stroke-width=".9"/>
      </g>`;
    case 'hammer':
      return `<g transform="translate(94,104) rotate(12)">
        <rect x="-2.4" y="-46" width="4.8" height="56" rx="2" fill="#7A4E2C" stroke="${OLx}" stroke-width="1.1"/>
        <rect x="-13" y="-62" width="26" height="18" rx="3" fill="#B9C4D2" stroke="${OLx}" stroke-width="1.3"/>
        <rect x="-13" y="-56" width="26" height="4" fill="${trim}" opacity=".9"/>
        <path d="M0 -44 L0 -30" stroke="${trim}" stroke-width="2"/>
      </g>`;
    case 'scythe':
      return `<g transform="translate(88,104) rotate(4)">
        <rect x="-2.2" y="-56" width="4.4" height="66" rx="2" fill="#5A3A24" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M0 -54 C12 -64 26 -58 29 -36 C22 -46 10 -50 1 -44Z" fill="#DDE6F2" stroke="${OLx}" stroke-width="1.3"/>
        <path d="M3 -45 C11 -51 20 -50 27 -40" fill="none" stroke="#fff" stroke-width="1" opacity=".7"/>
        <circle cx="0" cy="-47" r="2.4" fill="${trim}" stroke="${OLx}" stroke-width=".9"/>
      </g>`;
    case 'wand':
      return `<g transform="translate(96,104) rotate(10)">
        <rect x="-1.6" y="-42" width="3.2" height="50" rx="1.6" fill="#4A3A6A" stroke="${OLx}" stroke-width="1"/>
        <path d="M0 -48 l3.4 6.6 7.2 1 -5.2 5 1.2 7.2 -6.6 -3.4 -6.6 3.4 1.2 -7.2 -5.2 -5 7.2 -1Z" fill="${trim}" stroke="#8A5F16" stroke-width="1"/>
        <circle cx="0" cy="-41.4" r="2" fill="#FFF6D2"/>
      </g>`;
    case 'compass':
      return `<g transform="translate(88,96)">
        <circle cx="0" cy="-8" r="3.4" fill="${trim}" stroke="${OLx}" stroke-width="1.1"/>
        <path d="M0 -8 L-7 24" stroke="${trim}" stroke-width="3" stroke-linecap="round"/>
        <path d="M0 -8 L7 24" stroke="${trim}" stroke-width="3" stroke-linecap="round"/>
        <path d="M-7 24 L-7 30" stroke="#DDE6F2" stroke-width="2" stroke-linecap="round"/>
        <path d="M7 24 L7 30" stroke="#DDE6F2" stroke-width="2" stroke-linecap="round"/>
        <path d="M-9 8 A12 12 0 0 1 9 8" fill="none" stroke="${a.color}" stroke-width="1.4" opacity=".75"/>
        <circle cx="0" cy="-8" r="1.4" fill="#FFF6D2"/>
      </g>`;
    default:
      return '';
  }
}

/* ===================== SD 캐릭터 조립 ===================== */
let sprSeq = 0;
function heroSVG(h, mode, opts){
  opts = opts || {};
  const L = h.look;
  const a = ELEM[h.elem] || ELEM.fire;
  const T = TIER[h.tier] || TIER.N;
  const uid = 'h' + (++sprSeq);
  const skin = L.skin, skinD = L.skinD;
  const hc = L.hair, hd = L.hairD;
  const HS = hairSet(L.style, hc, hd);

  /* 머리 */
  const headBase = `
    <ellipse cx="32.5" cy="49" rx="6" ry="6.6" fill="${skin}" stroke="${OL}" stroke-width="1.2"/>
    <ellipse cx="87.5" cy="49" rx="6" ry="6.6" fill="${skin}" stroke="${OL}" stroke-width="1.2"/>
    <circle cx="60" cy="45" r="27.5" fill="${skin}" stroke="${OL}" stroke-width="1.6"/>`;

  /* 눈 — 삼국지풍 검은 눈 + 작은 반짝임 1점 */
  const K = EYE_K[L.eyeStyle] || EYE_K.normal;
  const eyeHi = Math.max(1.05, K.rx * .33);
  const eye = (cx) => {
    const cy = K.cy;
    let s = '';
    if(L.eyeStyle === 'sleepy'){
      s += `<path d="M${(cx-K.rx).toFixed(2)} ${cy} a${K.rx} ${K.ry} 0 0 0 ${(K.rx*2).toFixed(2)} 0 Z" fill="#2B2431"/>`;
      s += `<path d="M${(cx-K.rx-0.4).toFixed(2)} ${(cy-0.2).toFixed(2)} L${(cx+K.rx+0.4).toFixed(2)} ${(cy-0.6).toFixed(2)}" stroke="#2B2431" stroke-width="1.5" stroke-linecap="round"/>`;
    } else {
      s += `<ellipse cx="${cx}" cy="${cy}" rx="${K.rx}" ry="${K.ry}" fill="#2B2431"/>`;
      if(L.eyeStyle === 'sharp'){
        s += `<path d="M${(cx-K.rx-0.8).toFixed(2)} ${(cy-2.9).toFixed(2)} L${(cx+K.rx+0.8).toFixed(2)} ${(cy-1.4).toFixed(2)}" stroke="#2B2431" stroke-width="1.7" stroke-linecap="round"/>`;
      }
      if(L.eyeStyle === 'sparkle'){
        s += `<ellipse cx="${(cx+K.rx*.30).toFixed(2)}" cy="${(cy+K.ry*.36).toFixed(2)}" rx="${(K.rx*.26).toFixed(2)}" ry="${(K.ry*.20).toFixed(2)}" fill="#8FA0C0" opacity=".55"/>`;
      }
    }
    const hiCy = L.eyeStyle === 'sleepy' ? cy + 0.6 : cy - K.ry * .44;
    s += `<circle cx="${(cx - K.rx*.34).toFixed(2)}" cy="${hiCy.toFixed(2)}" r="${eyeHi.toFixed(2)}" fill="#FFFFFF" opacity=".95"/>`;
    return s;
  };
  const brows = (BROW_D[L.brow] || BROW_D.gentle).map(d =>
    `<path d="${d}" fill="none" stroke="${L.browColor || '#6B4A40'}" stroke-width="2.1" stroke-linecap="round" opacity=".88"/>`).join('');
  const nose = `<path d="M59 58.2 q1.6 1.4 3.2 .2" fill="none" stroke="${skinD}" stroke-width="1.3" stroke-linecap="round"/>`;
  const mouthD = MOUTH_D[L.mouth] || MOUTH_D.smile;
  const mouth = L.mouth === 'open'
    ? `<path d="${mouthD}" fill="#BE666C" stroke="#94424A" stroke-width="1" stroke-linejoin="round"/>`
    : `<path d="${mouthD}" fill="none" stroke="#A85E5E" stroke-width="1.5" stroke-linecap="round"/>`;
  const blush = `<ellipse cx="38.6" cy="57.4" rx="4.1" ry="2.1" fill="#FF9FB4" opacity="${L.blush}"/><ellipse cx="81.4" cy="57.4" rx="4.1" ry="2.1" fill="#FF9FB4" opacity="${L.blush}"/>`;

  /* 수염 */
  let beard = '';
  if(L.beard === 'long'){
    beard = `<path d="M43 58 C43 74 49 84 60 84 C71 84 77 74 77 58 C73 64 67 67 60 67 C53 67 47 64 43 58Z" fill="${hc}" stroke="${hd}" stroke-width="1.2"/>
      <path d="M60 62 C60 70 59 76 56 81" fill="none" stroke="${hd}" stroke-width="1" opacity=".6"/>
      <path d="M48 57 C52 60 56 61 60 60 C64 61 68 60 72 57" fill="none" stroke="${hd}" stroke-width="1.4"/>`;
  } else if(L.beard === 'short'){
    beard = `<path d="M45 60 C46 68 52 72 60 72 C68 72 74 68 75 60 C70 65 65 67 60 67 C55 67 50 65 45 60Z" fill="${hc}" stroke="${hd}" stroke-width="1.1" opacity=".95"/>`;
  } else if(L.beard === 'full'){
    beard = `<path d="M42 54 C41 76 49 90 60 90 C71 90 79 76 78 54 C74 62 68 66 60 66 C52 66 46 62 42 54Z" fill="${hc}" stroke="${hd}" stroke-width="1.3"/>
      <path d="M52 64 C56 68 64 68 68 64" fill="none" stroke="${hd}" stroke-width="1.2"/>
      <path d="M60 66 C60 74 59 80 56 86" fill="none" stroke="${hd}" stroke-width="1" opacity=".55"/>`;
  } else if(L.beard === 'goatee'){
    beard = `<path d="M54 69 C56 75 58 79 60 80 C62 79 64 75 66 69 C63 71 57 71 54 69Z" fill="${hc}" stroke="${hd}" stroke-width="1"/>
      <path d="M50 60 C54 57 57 58 60 60 C63 58 66 57 70 60 C66 63 63 63 60 62 C57 63 54 63 50 60Z" fill="${hc}" stroke="${hd}" stroke-width=".9"/>`;
  } else if(L.beard === 'stache'){
    beard = `<path d="M50 59 C54 56 57 57 60 59 C63 57 66 56 70 59 C66 62 63 62 60 61 C57 62 54 62 50 59Z" fill="${hc}" stroke="${hd}" stroke-width="1"/>`;
  }

  /* 의상 */
  const cape = `
    <path d="M42 78 C24 90 17 118 21 148 C27 143 32 146 35 150 C39 145 44 145 48 149 C51 146 55 146 58 149 C61 146 65 146 68 149 C72 145 77 145 81 150 C84 146 89 143 95 148 C99 118 92 90 74 78 C70 84 65 87 58 87 C51 87 46 84 42 78Z"
      fill="${L.cape}" stroke="${L.cape2}" stroke-width="1.5"/>
    <path d="M30 96 C26 112 25 130 27 143" fill="none" stroke="${L.cape2}" stroke-width="1.2" opacity=".55"/>
    <path d="M86 96 C90 112 91 130 89 143" fill="none" stroke="${L.cape2}" stroke-width="1.2" opacity=".55"/>`;

  const legs = `
    <path d="M47 116 L44.5 145 C44.2 149 46 151 49.5 151 L54 151 C57 151 58.4 149.4 58.4 146.6 L59 116Z" fill="${L.pants}" stroke="${OL}" stroke-width="1.3"/>
    <path d="M61 116 L60.6 146.6 C60.6 149.4 62 151 65 151 L69.5 151 C73 151 74.8 149 74.5 145 L72 116Z" fill="${L.pants}" stroke="${OL}" stroke-width="1.3"/>
    <path d="M42.5 144 C42 146 43 148 45 148 L53 148 C55 148 56 146.6 56 145 L56 141 L42.5 141Z" fill="${L.boot}" stroke="${OL}" stroke-width="1.2"/>
    <path d="M63.5 141 L63.5 145 C63.5 146.6 64.5 148 66.5 148 L74.5 148 C76.5 148 77.5 146 77 144 L76.5 141Z" fill="${L.boot}" stroke="${OL}" stroke-width="1.2"/>`;

  const torso = `
    <path d="M60 72 C48 72 41 77 40 85 L38 114 C37.6 119 40.4 122 45 122 L75 122 C79.6 122 82.4 119 82 114 L80 85 C79 77 72 72 60 72Z" fill="${L.coat}" stroke="${OL}" stroke-width="1.6"/>
    <path d="M60 76 C55 84 52 96 52 110" fill="none" stroke="${L.coat2}" stroke-width="1.6" opacity=".8"/>
    <path d="M60 76 C65 84 68 96 68 110" fill="none" stroke="${L.coat2}" stroke-width="1.6" opacity=".8"/>
    <path d="M41 101 C48 105 54 106 60 106 C66 106 72 105 79 101" fill="none" stroke="${L.coat2}" stroke-width="1.2" opacity=".55"/>
    <rect x="39.5" y="110" width="41" height="7" rx="3" fill="${L.trim}" stroke="${OL}" stroke-width="1.1"/>
    <circle cx="60" cy="113.5" r="2.7" fill="#FFF3C8" stroke="${OL}" stroke-width=".9"/>`;

  const collar = `
    <path d="M52 73 L60 84 L68 73 C66 71 63 70 60 70 C57 70 54 71 52 73Z" fill="#FBF3E2" stroke="${OL}" stroke-width="1.1"/>
    <path d="M60 84 L60 106" fill="none" stroke="${OL}" stroke-width="1" opacity=".35"/>`;

  const arms = `
    <path d="M43 80 C35 86 31.5 96 32 106" fill="none" stroke="${L.coat}" stroke-width="11" stroke-linecap="round"/>
    <path d="M43 80 C35 86 31.5 96 32 106" fill="none" stroke="${OL}" stroke-width="12.4" stroke-linecap="round" opacity=".16"/>
    <circle cx="32" cy="108" r="5.6" fill="${skin}" stroke="${OL}" stroke-width="1.2"/>
    <path d="M77 80 C84 84 87.5 90 88 97" fill="none" stroke="${L.coat}" stroke-width="11" stroke-linecap="round"/>
    <circle cx="88" cy="99" r="5.6" fill="${skin}" stroke="${OL}" stroke-width="1.2"/>
    <path d="M38.5 91 L34 97" stroke="${L.trim}" stroke-width="1.4" opacity=".8"/>
    <path d="M81.5 91 L86 96" stroke="${L.trim}" stroke-width="1.4" opacity=".8"/>`;

  const defs = `<defs>
    <radialGradient id="orb-${uid}" cx="34%" cy="30%" r="70%">
      <stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="${a.color}"/><stop offset="1" stop-color="${a.color2}"/>
    </radialGradient>
    <radialGradient id="aura-${uid}" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="${T.color}" stop-opacity=".55"/><stop offset="1" stop-color="${T.color}" stop-opacity="0"/>
    </radialGradient>
  </defs>`;
  const aura = opts.aura
    ? `<ellipse cx="60" cy="150" rx="46" ry="12" fill="url(#aura-${uid})"/>` : '';

  const body = `${aura}${cape}${HS.back}${legs}${torso}${collar}${arms}
    <path d="M54 68 h12 v10 h-12z" fill="${skinD}" stroke="${OL}" stroke-width="1.1"/>
    ${headBase}${eye(48.8)}${eye(71.2)}${nose}${mouth}${blush}${beard}
    ${HS.front}${HS.side}${brows}${accSet(L.acc, L)}${propSet(L.prop, L, uid, a, h.glyph)}`;

  if(mode === 'face'){
    const faceBody = `${HS.back}${headBase}${eye(48.8)}${eye(71.2)}${nose}${mouth}${blush}${beard}
      ${HS.front}${HS.side}${brows}${accSet(L.acc, L)}`;
    return `<svg viewBox="18 0 84 92" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">${defs}${faceBody}</svg>`;
  }
  return `<svg viewBox="0 0 120 160" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" preserveAspectRatio="xMidYMid meet">${defs}${body}</svg>`;
}

const BY = {};
HEROES_108.forEach(function(h){ BY[h.id] = h; });

/* ===================== 학생별 보유 · 강화 (GNS_SHARED) =====================
   저장은 gns-wallet.js 가 맡는다 — 활성 학생(gns-students-v1 · selected)마다
   코인 · 보유 위인 · XP · 펫 · 챕터를 따로 갖는다. gns-wallet.js 가 없으면
   예전처럼 이 파일이 gns_shared_v1 하나를 쓴다(구버전 화면 대비). */
const SKEY = 'gns_shared_v1';
const WALLET = () => (window.GNS_WALLET || null);
const STARTER = ['imhotep'];   /* gns-wallet.js 와 같게 */
const MAX_LV = 20, MAX_STAR = 5;
const LV_COST = lv => lv * 35;            /* 다음 레벨로 올리는 코인 */
const LV_MUL   = lv => 1 + 0.06 * (lv - 1);   /* 레벨 1당 +6% */
const STAR_MUL = st => 1 + 0.10 * (st - 1);   /* 별 1당 +10% */
const SKL_LV   = lv => 1 + 0.04 * (lv - 1);
const SKL_STAR = st => 1 + 0.16 * (st - 1);   /* ★승급은 스킬이 크게 */
const SKL_MUL  = (lv, st) => SKL_LV(lv) * SKL_STAR(st);

/* 4게임 공용 경험치 · 등급 — 코인과 함께 gns_shared_v1 에 쌓인다 */
const RANKS = [
  {xp:0,     name:'브론즈',   icon:'🥉'},
  {xp:400,   name:'실버',     icon:'🥈'},
  {xp:1000,  name:'골드',     icon:'🥇'},
  {xp:2200,  name:'플래티넘', icon:'💎'},
  {xp:4200,  name:'다이아',   icon:'🔷'},
  {xp:7500,  name:'마스터',   icon:'👑'},
  {xp:12000, name:'레전드',   icon:'🏆'}
];
function rankOf(xp){
  let r = RANKS[0];
  for(let i = 0; i < RANKS.length; i++){ if((xp|0) >= RANKS[i].xp) r = RANKS[i]; }
  return r;
}
function nextRank(xp){
  for(let i = 0; i < RANKS.length; i++){ if((xp|0) < RANKS[i].xp) return RANKS[i]; }
  return null;
}

function defaultState(){
  return {v:2, coins:0, xp:0, pet:{species:'fox', lv:1, name:'여우', icon:'🦊'},
    wins:0, pvpWins:0, battleClears:0, defenseWave:0, coopClears:0, owned:{}, updated:0};
}
function readState(){
  const W = WALLET();
  if(W && W.state){ try{ return W.state(); }catch(e){} }
  let d = null;
  try{ d = JSON.parse(localStorage.getItem(SKEY) || 'null'); }catch(e){}
  const s = Object.assign(defaultState(), (d && typeof d === 'object') ? d : {});
  if(typeof s.coins !== 'number' || !isFinite(s.coins)) s.coins = Math.floor(s.coins) || 0;
  if(!s.owned || typeof s.owned !== 'object' || Array.isArray(s.owned)) s.owned = {};
  /* 임호테프만 기본 보유 */
  STARTER.forEach(function(id){
    if(!s.owned[id]) s.owned[id] = {lv:1, star:1};
  });
  return s;
}
function writeState(s){
  const W = WALLET();
  if(W && W.write){
    try{ const r = W.write(s); emit(); return r; }catch(e){}
  }
  s.updated = Date.now();
  try{ localStorage.setItem(SKEY, JSON.stringify(s)); }catch(e){}
  emit();
  return s;
}
const listeners = [];
function emit(){
  for(let i = 0; i < listeners.length; i++){
    try{ listeners[i](api.state()); }catch(e){}
  }
}
window.addEventListener('storage', function(e){
  if(!e.key || e.key === SKEY || e.key === 'gns_shared_by_student_v1' || e.key === 'gns-students-v1' || e.key === 'gns-active-student-v1') emit();
});
if(WALLET() && WALLET().on) WALLET().on(function(){ emit(); });

function hero(id){ return BY[id] || null; }
function price(id){ const h = BY[id]; return h ? h.price : 0; }
function own(id){
  const s = readState();
  const o = s.owned[id];
  return o ? {lv: Math.max(1, Math.min(MAX_LV, o.lv|0)), star: Math.max(1, Math.min(MAX_STAR, o.star|0))} : null;
}
function isOwned(id){ return !!own(id); }

function stats(id){
  const h = BY[id]; if(!h) return null;
  const o = own(id) || {lv:1, star:1};
  const am = LV_MUL(o.lv) * STAR_MUL(o.star);
  const sm = SKL_MUL(o.lv, o.star);
  const lP = h.lSkill.power * sm, rP = h.rSkill.power * sm;
  return {
    lv: o.lv, star: o.star, owned: !!own(id),
    atk: Math.round(h.atk * am), hp: Math.round(h.hp * am),
    spd: Math.round(h.spd * (1 + 0.012 * (o.lv - 1)) * (1 + 0.02 * (o.star - 1))),
    range: h.range,
    atkMul: am, hpMul: am, skillMul: sm,
    lPower: lP, rPower: rP,
    lPct: Math.round(lP * 100), rPct: Math.round(rP * 100),
    baseAtk: h.atk, baseHp: h.hp
  };
}

function buyOrStarUp(id){
  const h = BY[id];
  if(!h) return {ok:false, reason:'no_hero'};
  const s = readState();
  const o = s.owned[id];
  if(!o){                                   /* ① 미보유 → 해금 */
    if(s.coins < h.price) return {ok:false, reason:'no_coin', need:h.price - s.coins, coins:s.coins};
    s.coins -= h.price;
    s.owned[id] = {lv:1, star:1, buy:1};
    writeState(s);
    return {ok:true, type:'buy', id:id, spent:h.price, coins:s.coins, owned:{lv:1, star:1}};
  }
  if((o.star|0) >= MAX_STAR) return {ok:false, reason:'max_star', coins:s.coins};   /* ② ★5 */
  if(s.coins < h.price) return {ok:false, reason:'no_coin', need:h.price - s.coins, coins:s.coins};
  s.coins -= h.price;
  o.star = Math.min(MAX_STAR, (o.star|0) + 1);
  s.owned[id] = {lv: Math.max(1, o.lv|0), star: o.star, buy:1};
  writeState(s);
  return {ok:true, type:'star', id:id, spent:h.price, coins:s.coins, owned:{lv:s.owned[id].lv, star:s.owned[id].star}};
}

function levelUp(id){
  const h = BY[id];
  if(!h) return {ok:false, reason:'no_hero'};
  const s = readState();
  const o = s.owned[id];
  if(!o) return {ok:false, reason:'not_owned'};
  const lv = Math.max(1, o.lv|0);
  if(lv >= MAX_LV) return {ok:false, reason:'max_lv', coins:s.coins};
  const cost = LV_COST(lv);
  if(s.coins < cost) return {ok:false, reason:'no_coin', need:cost - s.coins, coins:s.coins};
  s.coins -= cost;
  s.owned[id] = {lv: lv + 1, star: Math.max(1, o.star|0), buy:1};
  writeState(s);
  return {ok:true, type:'level', id:id, spent:cost, coins:s.coins, owned:s.owned[id]};
}

function addCoins(n, why){
  const s = readState();
  s.coins = Math.max(0, Math.round(s.coins + n));
  writeState(s);
  return {ok:true, coins:s.coins, delta:n, why:why || 'bonus'};
}

/* 전투·디펜스 보상 — 코인 + 경험치를 한 번에 적립한다.
   g = {coins, xp, win, mode:'battle'|'pvp'|'defense'|'coop'} */
function addReward(g){
  g = g || {};
  const s = readState();
  const coins = Math.round(g.coins || 0);
  const xp = Math.round(g.xp || 0);
  s.coins = Math.max(0, s.coins + coins);
  s.xp = Math.max(0, (s.xp | 0) + xp);
  if(g.win){
    s.wins = (s.wins | 0) + 1;
    if(g.mode === 'pvp') s.pvpWins = (s.pvpWins | 0) + 1;
    if(g.mode === 'battle') s.battleClears = (s.battleClears | 0) + 1;
    if(g.mode === 'coop') s.coopClears = (s.coopClears | 0) + 1;
  }
  writeState(s);
  return {ok:true, coins:s.coins, xp:s.xp, coinsGain:coins, xpGain:xp,
    rank:rankOf(s.xp), next:nextRank(s.xp)};
}

/* 입장료 — 게임 한 판을 시작할 때 공부 코인을 쓴다 */
function spendCoins(n, why){
  n = Math.max(0, Math.round(n || 0));
  const s = readState();
  if(s.coins < n) return {ok:false, reason:'no_coin', need:n - s.coins, coins:s.coins, cost:n};
  s.coins -= n;
  writeState(s);
  return {ok:true, coins:s.coins, spent:n, why:why || 'entry'};
}

const api = {
  KEY: SKEY, MAX_LV: MAX_LV, MAX_STAR: MAX_STAR, STARTER: STARTER.slice(),
  state: readState, hero: hero, price: price, own: own, isOwned: isOwned,
  stats: stats, getHeroStats: stats, getHero: hero,
  levelCost: id => { const o = own(id); return o ? LV_COST(o.lv) : 0; },
  buyOrStarUp: buyOrStarUp, levelUp: levelUp, addCoins: addCoins, spendCoins: spendCoins,
  addReward: addReward, RANKS: RANKS,
  xp: () => readState().xp | 0,
  rank: xp => rankOf(xp == null ? (readState().xp | 0) : xp),
  nextRank: xp => nextRank(xp == null ? (readState().xp | 0) : xp),
  ownedCount: () => Object.keys(readState().owned).length,
  on: fn => { listeners.push(fn); return () => { const i = listeners.indexOf(fn); if(i >= 0) listeners.splice(i, 1); }; },
  emit: emit
};

/* ===================== export ===================== */
window.GNS_HEROES_108 = HEROES_108;
window.GNS_ELEM = ELEM;
window.GNS_ELEM_ORDER = ELEM_ORDER;
window.GNS_ELEM_BEATS = ELEM_BEATS;
window.GNS_ELEM_MULT = elemMult;
window.GNS_TIER = TIER;
window.GNS_TIER_ORDER = TIER_ORDER;
window.getHero108SVG = function(id, opts){
  const h = BY[id]; if(!h) return '';
  opts = opts || {};
  return heroSVG(h, opts.mode === 'face' ? 'face' : 'full', opts);
};

/* ===================== SD 일러스트 PNG — 강화 1~5단계 =====================
   108명 전원 × 5단계 (투명 배경 256×256, 삼국지 조합 디펜스풍 2등신)
     1단계 assets/heroes-base/{id}.png — 수수한 초심자(학자) 복장
     2단계 assets/heroes-s2/{id}.png   — 여행길 차림 (스카프·가방·긴 옷자락)
     3단계 assets/heroes-s3/{id}.png   — 가죽 경갑 · 짧은 망토
     4단계 assets/heroes-s4/{id}.png   — 판금 갑주 · 기사단 장식
     5단계 assets/heroes/{id}.png      — 각성 (왕관 · 후광 · 신무구)
   단계 판정: Lv.1~5 → 1~5단계, ★1~5 → 1~5단계 중 높은 쪽.
   → Lv.5 또는 ★5 에서 5단계 '각성'. (예전 2단계 시절의 '각성 후'가 그대로 5단계)
   opts.stage(1~5 · 'base'/'plain' · 's2'~'s4' · 'awake'/'awakened') · opts.awakened ·
   opts.lv·opts.star 로 직접 지정할 수 있고, 아무것도 주지 않으면 지금 학생이 보유한
   그 위인의 ★/Lv 를 읽어 자동으로 고른다.
   PNG 가 있는 위인은 SVG 대신 PNG 로 그린다(전원 PNG).
   기존 CSS(.slot .art svg · .u-spr svg · .h-art svg …)를 그대로 쓰기 위해
   <svg> 안에 <image> 로 감싼다 — 크기·바닥정렬·필터·좌우반전이 그대로 적용된다. */
const SD_PNG = {
  /* 1차 12명 */
  gauss:1, newton:1, pythagoras:1, euclid:1, pascal:1, ada:1,
  einstein:1, ramanujan:1, aristotle:1, euler:1, aljabr:1, turing:1,
  /* 2차 24명 — SSR 9 · SR 15 */
  archimedes:1, cantor:1, hypatia:1, leibniz:1, fourier:1, shannon:1,
  noether:1, kepler:1, davinci:1,
  fermat:1, riemann:1, descartes:1, napier:1, galois:1, menelaus:1,
  mobius:1, bernoulli:1, laplace:1, poincare:1, galileo:1, copernicus:1,
  curie:1, mendel:1, choiseokjeong:1,
  /* 3차 28명 — 남은 SR 4 · R 24 */
  diophantus:1, apollonius:1, klein:1, escher:1,
  tesla:1, edison:1, fibonacci:1, jangyeongsil:1, plato:1, thales:1,
  faraday:1, watt:1, bell:1, ampere:1, bohr:1, schrodinger:1,
  heisenberg:1, lavoisier:1, khayyam:1, tartaglia:1, demorgan:1, bayes:1,
  durer:1, brunelleschi:1, mersenne:1, vitruvius:1, peano:1, mahavira:1,
  /* 4차 44명 — 남은 N 36 · R 8 (전원 PNG 완성) */
  fractio:1, prime:1, equal:1, ahmose:1, liuhui:1, oresme:1, stevin:1, recorde:1,
  harriot:1, burgi:1, briggs:1,
  angle:1, circle:1, mirror:1, imhotep:1, ictinus:1, apollodorus:1, polykleitos:1,
  theodorus:1, dinostratus:1, desargues:1, poncelet:1, monge:1, eutocius:1, alhazen:1,
  ratio:1, curve:1, chance:1, ctesibius:1, hooke:1, foucault:1, boyle:1, joule:1,
  roentgen:1, guericke:1, anaximander:1, zeno:1, eudoxus:1, hipparchus:1, ptolemy:1,
  biruni:1, zhangheng:1, shenkuo:1, pappus:1
};
const SD_STAGE_ROOT = ['',            /* 0 — 없음 */
  'assets/heroes-base/',  /* 1단계 — 강화 전, 수수한 학자 */
  'assets/heroes-s2/',    /* 2단계 */
  'assets/heroes-s3/',    /* 3단계 */
  'assets/heroes-s4/',    /* 4단계 */
  'assets/heroes/'        /* 5단계 — 각성 */
];
const SD_STAGE_MAX = 5;
const SD_STAGE_KO = ['', '입문', '견습', '숙련', '정예', '각성'];
const SD_STAGE_EN = ['', 'ROOKIE', 'TRAVELER', 'VETERAN', 'ELITE', 'AWAKENED'];
const AWAKEN_STAR = 5, AWAKEN_LV = 5;      /* ★5 또는 Lv.5 = 5단계 각성 */
window.GNS_SD_PNG = SD_PNG;
window.GNS_AWAKEN = { star: AWAKEN_STAR, lv: AWAKEN_LV };
window.GNS_SD_STAGE = {
  max: SD_STAGE_MAX, roots: SD_STAGE_ROOT.slice(0),
  ko: SD_STAGE_KO.slice(0), en: SD_STAGE_EN.slice(0),
  awaken: { star: AWAKEN_STAR, lv: AWAKEN_LV }
};

function sdClampStage(n){
  n = Math.round(+n || 1);
  return n < 1 ? 1 : (n > SD_STAGE_MAX ? SD_STAGE_MAX : n);
}
/* opts.stage 값 해석 — 1~5 숫자, '1'~'5', 'base'/'plain', 's2'~'s4', 'awake'/'awakened' */
function sdStageArg(v){
  if(v == null || v === '') return 0;
  if(typeof v === 'number') return sdClampStage(v);
  const s = String(v).trim().toLowerCase();
  if(/^[1-5]$/.test(s)) return sdClampStage(s);
  if(s === 'base' || s === 'plain' || s === 's1' || s === 'rookie' || s === 'start') return 1;
  if(s === 's2' || s === 'travel' || s === 'traveler') return 2;
  if(s === 's3' || s === 'veteran') return 3;
  if(s === 's4' || s === 'elite') return 4;
  if(s === 'awake' || s === 'awakened' || s === 's5' || s === 'max') return SD_STAGE_MAX;
  return 0;
}
/* 레벨·별 → 단계 — Lv.1~5 · ★1~5 중 높은 쪽 */
function sdStageOf(lv, star){
  return Math.max(sdClampStage(lv || 1), sdClampStage(star || 1));
}
/* 이 위인이 지금 몇 단계인가? (1~5)
   · opts.stage / opts.awakened / opts.lv·opts.star 가 있으면 그것을 우선
   · 없으면 보유 상태(★/Lv)를 읽어 자동 판정 → 미보유는 1단계 */
function heroStageOf(id, opts){
  opts = opts || {};
  const fixed = sdStageArg(opts.stage);
  if(fixed) return fixed;
  if(opts.awakened != null) return opts.awakened ? SD_STAGE_MAX : 1;
  if(opts.lv != null || opts.star != null) return sdStageOf(opts.lv, opts.star);
  try{
    const o = own(id);
    if(o) return sdStageOf(o.lv, o.star);
  }catch(e){}
  return 1;
}
function isAwakened(id, opts){ return heroStageOf(id, opts) >= SD_STAGE_MAX; }

window.isHero108Awakened = isAwakened;
window.getHero108Stage = heroStageOf;
window.getHero108StageName = function(n){ return SD_STAGE_KO[sdClampStage(n)]; };
window.getHero108PNG = function(id, opts){
  if(!SD_PNG[id]) return '';
  return SD_STAGE_ROOT[heroStageOf(id, opts)] + id + '.png';
};
window.getHero108Art = function(id, opts){
  opts = opts || {};
  const face = opts.mode === 'face';
  const stage = heroStageOf(id, opts);
  const src = window.getHero108PNG(id, opts);
  if(src){
    /* face: 머리·어깨만 잘라 보여준다 (캐릭터 초상 원) */
    const vb = face ? '19 2 62 62' : '0 0 100 100';
    const par = face ? 'xMidYMin slice' : 'xMidYMax meet';
    const cls = 'gns-sd s' + stage + (stage === SD_STAGE_MAX ? ' awake' : (stage === 1 ? ' plain' : ''));
    return '<svg class="' + cls + '" data-id="' + id + '"'
      + ' data-stage="' + stage + '" data-stage-name="' + SD_STAGE_KO[stage] + '" data-src="' + src + '"'
      + ' viewBox="' + vb + '" preserveAspectRatio="' + par + '" aria-hidden="true">'
      + '<image href="' + src + '" x="0" y="0" width="100" height="100" preserveAspectRatio="xMidYMid meet"></image>'
      + '</svg>';
  }
  return window.getHero108SVG ? window.getHero108SVG(id, {mode: face ? 'face' : 'full', aura: opts.aura}) : '';
};

/* 편의 — 위인 객체({id, lv, star}) 또는 id 로 바로 단계·그림을 얻는다.
     heroStage('gauss')                  → 지금 보유 단계 1~5
     heroStage({id:'gauss', lv:4})       → 4
     heroImage({id:'gauss'}, 3)          → 3단계 일러스트 SVG
     heroImage('gauss', 1)               → 1단계 일러스트 SVG */
window.heroStage = function(hero, opts){
  const obj = (hero && typeof hero === 'object');
  const id = obj ? (hero.id || hero.heroId || hero.key) : hero;
  const base = obj ? {lv: hero.lv, star: hero.star} : {};
  if(opts && typeof opts === 'object') return heroStageOf(id, Object.assign({}, base, opts));
  if(opts != null) return heroStageOf(id, Object.assign({}, base, {stage: opts}));
  return heroStageOf(id, base);
};
window.heroImage = function(hero, stage, opts){
  const obj = (hero && typeof hero === 'object');
  const id = obj ? (hero.id || hero.heroId || hero.key) : hero;
  const base = obj ? {lv: hero.lv, star: hero.star} : {};
  const o = Object.assign({}, base, (opts && typeof opts === 'object') ? opts : {});
  if(stage != null) o.stage = stage;
  return window.getHero108Art(id, o);
};
window.GNS_HERO_STAGE = {
  max: SD_STAGE_MAX, ko: SD_STAGE_KO.slice(0), en: SD_STAGE_EN.slice(0), roots: SD_STAGE_ROOT.slice(0),
  awaken: { star: AWAKEN_STAR, lv: AWAKEN_LV },
  of: heroStageOf, ofLvStar: sdStageOf,
  path: function(id, stage){ return SD_STAGE_ROOT[sdClampStage(stage)] + id + '.png'; },
  art: function(id, stage, opts){ return window.heroImage(id, stage, opts); }
};
window.GNS_SHARED = api;
})();
