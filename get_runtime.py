import json,urllib.request,zstandard,zipfile,tarfile,io,os,hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B='https://conda.anaconda.org/conda-forge/win-64/'
rd=json.loads(zstandard.ZstdDecompressor().stream_reader(urllib.request.urlopen(B+'repodata.json.zst')).read())
allp={**rd.get('packages',{}),**rd.get('packages.conda',{})}
def best(name,pred=lambda v:True):
    c=[(k,v) for k,v in allp.items() if v['name']==name and pred(v)]
    key=lambda kv:([int(x) if x.isdigit() else 0 for x in kv[1]['version'].replace('p','.').split('.')],kv[1].get('build_number',0),kv[1].get('timestamp',0),kv[0].endswith('.conda'))
    return max(c,key=key)
want=[best('python',lambda v:v['version'].startswith('3.12.') and v['build'].endswith('cpython'))]
for n in ['vc14_runtime','vcomp14','ucrt','libffi','bzip2','libzlib','liblzma','libexpat','libsqlite']:
    want.append(best(n))
want.append(best('openssl',lambda v:v['version'].startswith('3.')))   # _ssl из Python 3.12 собран с OpenSSL 3
os.makedirs('env',exist_ok=True)
for fn,m in want:
    data=urllib.request.urlopen(B+fn).read()
    assert hashlib.sha256(data).hexdigest()==m['sha256'],fn
    print(fn,len(data))
    if fn.endswith('.conda'):
        z=zipfile.ZipFile(io.BytesIO(data))
        for n in z.namelist():
            if n.startswith('pkg-'):
                tarfile.open(fileobj=io.BytesIO(zstandard.ZstdDecompressor().stream_reader(z.read(n)).read())).extractall('env',filter='data')
    else: tarfile.open(fileobj=io.BytesIO(data),mode='r:bz2').extractall('env',filter='data')
