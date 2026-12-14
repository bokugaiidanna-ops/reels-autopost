"""指定したショートコードの自分のリールの動画と全文キャプションを ref/okane/<code>/ に保存（再制作の参考用）"""
import json, os, urllib.request
VER='v23.0'; HOSTS=['https://graph.facebook.com/'+VER,'https://graph.instagram.com/'+VER]
tok=os.environ['IG_TOKEN_OKANE']; uid='17841477284747057'
codes=os.environ['CODES'].split(',')
def get(p):
    for h in HOSTS:
        try:
            with urllib.request.urlopen(f'{h}/{p}',timeout=60) as r: return json.loads(r.read().decode())
        except Exception as e: err=e
    raise err
path=f'{uid}/media?fields=id,permalink,caption,media_url,timestamp,like_count&limit=100&access_token={tok}'
found={}
for _ in range(5):
    d=get(path)
    for m in d.get('data',[]):
        c=m.get('permalink','').rstrip('/').split('/')[-1]
        if c in codes: found[c]=m
    nxt=d.get('paging',{}).get('next')
    if not nxt or len(found)==len(codes): break
    path=nxt.split('/',4)[4]
for c,m in found.items():
    os.makedirs(f'ref/okane/{c}',exist_ok=True)
    open(f'ref/okane/{c}/caption.txt','w').write(m.get('caption',''))
    json.dump({k:m.get(k) for k in ('id','permalink','timestamp','like_count')},open(f'ref/okane/{c}/meta.json','w'),ensure_ascii=False)
    if m.get('media_url'):
        urllib.request.urlretrieve(m['media_url'],f'ref/okane/{c}/video.mp4')
    print(c,'ok')
print('missing',[c for c in codes if c not in found])
