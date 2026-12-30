#!/usr/bin/env python3
# Scrape real 2026/27 Iran Pro League data from footba11.co
import json, re, time, sys
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup

UA = {'User-Agent': 'Mozilla/5.0'}
BASE = 'https://footba11.co'

def fetch(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'ignore')
        except Exception as e:
            last = e
            time.sleep(1.2 * (i + 1))
    raise last

def toint(s, default=0):
    if s is None: return default
    s = str(s).strip().replace('٬', '').replace(',', '').replace('٫', '.')
    s = ''.join(str(int(ch)) if ('\u06f0' <= ch <= '\u06f9') else ch for ch in s)
    s = ''.join(str(int(ch)) if ('\u0660' <= ch <= '\u0669') else ch for ch in s)
    try: return int(float(s))
    except Exception: return default

def lines_of(soup):
    return [l.strip() for l in soup.get_text("\n").splitlines() if l.strip()]

def val_before(lines, label):
    for i, l in enumerate(lines):
        if l == label and i > 0:
            return lines[i-1]
    return None

def parse_player_extra(pid):
    """Fetch player page + season stats JSON from footba11."""
    out = {}
    # season stats JSON (2026-2027 league)
    try:
        raw = fetch(f'{BASE}/json/player/{pid}/season-stats/2026-2027', tries=2)
        data = json.loads(raw)
        for item in data if isinstance(data, list) else []:
            if item.get('tournament', {}).get('id') == 27:
                ov = item.get('stats', {}).get('overall', {})
                def sm(k):
                    v = ov.get(k)
                    return int(round(v.get('sum'))) if isinstance(v, dict) and v.get('sum') is not None else 0
                out['apps'] = sm('played'); out['minutes'] = sm('minPlayed')
                out['goals'] = sm('goal'); out['assists'] = sm('assist')
                out['started'] = sm('started')
                out['yellow'] = sm('yellowCard'); out['red'] = sm('redCard')
                break
    except Exception as e:
        out['apps'] = out['goals'] = out['assists'] = 0
    return out

def parse_player_page(pid):
    out = {}
    try:
        html = fetch(f'{BASE}/player/{pid}/_', tries=2) if False else None
    except Exception:
        html = None
    return out

def fetch_player_detail(p):
    pid = p['f11id']
    detail = {}
    # HTML page needs slug? footba11 redirects /player/{id}/anything ? test showed slug works; use id with name slug from link if stored
    url = p.get('link')
    if url:
        try:
            html = fetch(url, tries=2)
            soup = BeautifulSoup(html, 'html.parser')
            lines = lines_of(soup)
            age_raw = val_before(lines, 'سن')
            detail['age'] = toint(age_raw, p.get('age') or 0) or None
            dob = val_before(lines, 'سن')  # placeholder overwritten below
            # dob is line before 'سن' minus 1 i.e. two lines before label
            for i, l in enumerate(lines):
                if l == 'سن' and i >= 2:
                    detail['dob'] = lines[i-2] if False else None
                    # layout: {age} \n ({dob}) \n سن  -> age at i-2, dob at i-1
                    detail['age'] = toint(lines[i-2], 0) or None
                    detail['dob'] = lines[i-1] or None
                    break
            h = val_before(lines, 'قد')
            detail['height'] = toint(re.sub(r'[^0-9]', '', h or ''), 0) or None
            detail['posFa'] = val_before(lines, 'پست اصلی') or None
            detail['foot'] = val_before(lines, 'پای تخصصی') or None
        except Exception as e:
            detail['err'] = str(e)[:120]
    stats = parse_player_extra(pid)
    detail.update(stats)
    return detail

def main():
    print('Fetching tournament page...', flush=True)
    html = fetch(f'{BASE}/tournament/27/%D9%84%DB%8C%DA%AF-%D8%A8%D8%B1%D8%AA%D8%B1-%D8%A7%DB%8C%D8%B1%D8%A7%D9%86')
    soup = BeautifulSoup(html, 'html.parser')
    standings_box = soup.select_one('div.standings.active') or soup
    teams = []
    for row in standings_box.select('.standings-row[data-teamid]'):
        tid = int(row['data-teamid'])
        a = row.find('a', href=lambda h: h and '/team/' in h)
        name = a.get_text(strip=True) if a else ''
        link = a['href'] if a else f'{BASE}/team/{tid}/_'
        logo_img = row.find('img')
        logo = ''
        if logo_img:
            logo = logo_img.get('data-lazy') or logo_img.get('src') or ''
        def cell(cls):
            e = row.find('div', class_=cls)
            return e.get_text(" ", strip=True) if e else ''
        goals = cell('goals')
        gf = ga = 0
        m = re.match(r'(\d+)\s*:\s*(\d+)', goals.replace('٬', ''))
        if m: gf, ga = int(m.group(1)), int(m.group(2))
        teams.append({
            'f11id': tid, 'name': name, 'link': link, 'logo': logo,
            'rank': toint(cell('standings-rank')),
            'played': toint(cell('played')), 'won': toint(cell('wins')),
            'drawn': toint(cell('draws')), 'lost': toint(cell('losses')),
            'gf': gf, 'ga': ga, 'pts': toint(cell('points')),
        })
    teams.sort(key=lambda x: x['rank'])
    print(f'Teams: {len(teams)}')
    for t in teams: print(t['rank'], t['name'], t['played'], t['pts'])

    for t in teams:
        print(f"--- {t['name']} ---", flush=True)
        # team page: coach, stadium, capacity, location
        try:
            thtml = fetch(t['link'])
            tsoup = BeautifulSoup(thtml, 'html.parser')
            lines = lines_of(tsoup)
            t['coach'] = val_before(lines, 'سرمربی') or ''
            t['stadium'] = val_before(lines, 'استادیوم') or ''
            cap = val_before(lines, 'ظرفیت استادیوم') or ''
            t['capacity'] = toint(cap, 0)
            loc = val_before(lines, 'مکان استادیوم') or ''
            t['location'] = loc
            if '،' in loc:
                t['city'] = loc.split('،')[-1].strip()
            else:
                t['city'] = loc
        except Exception as e:
            print(' team page err', e); t['coach'] = t['stadium'] = t['city'] = ''
        # squad page
        squad_url = f"{BASE}/team/{t['f11id']}/squad/_"
        # build from link pattern: replace team name slug with /squad/_
        link_base = t['link'].rsplit('/', 1)[0]
        squad_url = f"{link_base}/squad/_"
        try:
            shtml = fetch(squad_url)
        except Exception as e:
            print(' squad err', e); shtml = ''
        ssoup = BeautifulSoup(shtml, 'html.parser')
        players = []
        for d in ssoup.select('div.player'):
            classes = ' '.join(d.get('class', []))
            if 'position-ch' in classes:
                a = d.find('a', href=lambda h: h and '/manager/' in h)
                if a and not t.get('coach'):
                    t['coach'] = a.get('title') or a.get_text(" ", strip=True)
                continue
            a = d.find('a', href=lambda h: h and '/player/' in h)
            if not a: continue
            m = re.search(r'/player/(\d+)/', a['href'])
            if not m: continue
            pid = int(m.group(1))
            name_el = d.find('strong', itemprop='name') or a
            name = (name_el.get_text(strip=True) if name_el else '') or a.get('title') or ''
            num_el = d.find('strong', class_='shirt-no')
            num = toint(num_el.get_text(strip=True), 0) if num_el else 0
            pos = 'MF'
            if 'position-gk' in classes: pos = 'GK'
            elif 'position-df' in classes: pos = 'DF'
            elif 'position-fw' in classes: pos = 'FW'
            elif 'position-mf' in classes: pos = 'MF'
            country_el = d.find('div', class_='country')
            country = ''
            if country_el:
                spans = [s.get_text(strip=True) for s in country_el.find_all('span') if s.get_text(strip=True)]
                country = spans[-1] if spans else ''
            img = d.find('img')
            photo = ''
            if img:
                photo = img.get('data-lazy') or img.get('src') or ''
            if 'placeholders/player' in photo:
                photo = ''
            else:
                photo = photo.split('?')[0]
            clean_link = f"{BASE}/player/{pid}/_"
            players.append({
                'f11id': pid, 'name': name, 'num': num, 'pos': pos,
                'country': country, 'photo': photo, 'link': a['href'],
            })
        t['players'] = players
        print(f" players: {len(players)} coach={t.get('coach')} stadium={t.get('stadium')} cap={t.get('capacity')}")
        with open('/home/user/real_data_partial.json', 'w', encoding='utf-8') as f:
            json.dump({'teams': teams}, f, ensure_ascii=False, indent=1)

    # player details in parallel
    allp = []
    for t in teams:
        for p in t['players']:
            allp.append((t, p))
    print(f'Fetching details for {len(allp)} players...', flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch_player_detail, p): (t, p) for t, p in allp}
        for fut in as_completed(futs):
            t, p = futs[fut]
            try:
                det = fut.result()
            except Exception as e:
                det = {'err': str(e)[:120]}
            p.update({k: v for k, v in det.items() if v is not None})
            done += 1
            if done % 50 == 0:
                print(f' {done}/{len(allp)}', flush=True)
                with open('/home/user/real_data_partial.json', 'w', encoding='utf-8') as f:
                    json.dump({'teams': teams}, f, ensure_ascii=False, indent=1)

    with open('/home/user/real_data.json', 'w', encoding='utf-8') as f:
        json.dump({'teams': teams, 'source': 'footba11.co season 2026/2027'}, f, ensure_ascii=False, indent=1)
    print('DONE saved real_data.json')
    tot = sum(len(t['players']) for t in teams)
    withstats = sum(1 for t in teams for p in t['players'] if p.get('apps'))
    print(f'total players {tot}, with league apps {withstats}')
    print('top scorers:')
    scorers = sorted([(p.get('goals', 0), p['name'], t['name'], p.get('apps', 0)) for t in teams for p in t['players']], reverse=True)
    for s in scorers[:12]: print(s)

if __name__ == '__main__':
    main()
