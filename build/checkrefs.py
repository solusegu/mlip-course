import json, re, sys, time, urllib.request, urllib.parse, html as H, concurrent.futures as cf
src = open('build/build.py').read()
weeks = ''.join(open(f'build/w{i}.html').read() for i in (1,2,3,4)) + open('build/schemes.html').read() + open('build/reaction_conditions.html').read() + open('build/bonus.html').read() + open('build/appx.html').read()
# collect key -> cite text
pairs = {}
for m in re.finditer(r'<!--REFS\n(.*?)-->', weeks, re.S):
    for line in m.group(1).strip().splitlines():
        if line.strip():
            k, c, w = [x.strip() for x in line.split('|', 2)]; pairs[k] = c
for k, c in re.findall(r"'(10\.[^']+|arXiv:[^']+)': '((?:[^'\\]|\\.)*)'", src): pairs.setdefault(k, c)
for k, c in re.findall(r"\('(10\.[^']+|arXiv:[^']+)', '((?:[^'\\]|\\.)*)'\)", src): pairs.setdefault(k, c)
def get(url):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'course-ref-check/1.0'})
            return urllib.request.urlopen(req, timeout=30).read().decode('utf8', 'replace')
        except Exception as e:
            err = e; time.sleep(2 + 2*i)
    return None
def check(item):
    k, c = item
    if k.lower().startswith('http'): return (k, 'URL', 'checked by hand')
    plain = H.unescape(re.sub('<[^>]+>', '', c))
    yr = re.findall(r'\((\d{4})\)', plain); yr = yr[-1] if yr else None
    first = re.split(r'[ ,&]', plain.strip())[0]
    if k.lower().startswith('arxiv:'):   # arXiv registers every paper with DataCite, which does not throttle like arXiv's own API
        t = get('https://api.datacite.org/dois/10.48550/arxiv.' + k[6:])
        if not t: return (k, 'ARXIV-FAIL', plain[:80])
        m = json.loads(t)['data']['attributes']; auth = m['creators'][0]['name']
        norm = lambda x: __import__('unicodedata').normalize('NFKD', x).encode('ascii', 'ignore').decode().lower()
        name = re.split(r' et al|,| &', plain)[0].split()[-1]
        return (k, 'OK' if norm(name) in norm(auth) else 'AUTHOR?', f"{' '.join(m['titles'][0]['title'].split())[:70]} | {auth} | cite: {plain[:60]}")
    t = get('https://api.crossref.org/works/' + urllib.parse.quote(k))
    if not t: return (k, 'CR-FAIL', plain[:80])
    try: m = json.loads(t)['message']
    except Exception: return (k, 'CR-BAD', plain[:80])
    title = (m.get('title') or [''])[0]; au = [a.get('family', a.get('name', '')) for a in m.get('author', [])]
    y = str((m.get('issued', {}).get('date-parts') or [[None]])[0][0])
    probs = []
    if yr and y != yr and not (yr and y and abs(int(y) - int(yr)) <= 1): probs.append(f'year {y}≠{yr}')
    def norm(s): return __import__('unicodedata').normalize('NFKD', s).replace('’', "'").encode('ascii', 'ignore').decode().lower()
    if au and first and not any(norm(first) == norm(a) or norm(first) in norm(a) for a in au[:1] + au[:3]): probs.append(f'author {au[:2]} vs {first}')
    return (k, 'OK' if not probs else 'CHECK ' + '; '.join(probs), f'{title[:70]} | {y} | {", ".join(au[:2])}')
items = sorted(pairs.items())
res = []
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(check, items): res.append(r)
bad = [r for r in res if r[1] != 'OK']
print('checked', len(res), 'problems', len(bad))
for r in bad: print(r)
json.dump(res, open('out/refcheck.json', 'w'), indent=1)
