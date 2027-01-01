import sys,zipfile,re,shutil
src,dst=sys.argv[1],sys.argv[2]
zin=zipfile.ZipFile(src); zout=zipfile.ZipFile(dst,"w",zipfile.ZIP_DEFLATED)
def fix(m):
  return m.group(1)+re.sub(r" {2,}",lambda s:"\u00a0"*len(s.group(0)),m.group(2))+m.group(3)
for it in zin.infolist():
  data=zin.read(it.filename)
  if it.filename=="word/document.xml":
    t=data.decode("utf-8"); t=re.sub(r'(<w:t xml:space="preserve">)([^<]*)(</w:t>)',fix,t); data=t.encode("utf-8")
  zout.writestr(it,data)
zout.close()
