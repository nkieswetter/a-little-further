"""Independently identify the original approved 03 complete opening in
the inherited film and the exact 648-picture editorial portion."""
from spans import *
def history():
    orig=Path('../03/Delivery/Review/01_Opening.mp4')
    footage=read('../04/Evidence/Checkpoint.json')
    key=footage['source'][0]
    assert key['count']==648 and key['sha256']==sha(orig)=='627eb789a56347d8df32a9ad8131c494f962c88aa95f39e619b166303724ed2d'
    h=preserved(0,648)
    assert footage['vcl'][:648]==h[2] and footage['yuv'][:648]==h[3] and footage['check']['decoded_srgb'][:648]==h[4]
    code,plane=parse(orig)
    assert code==h[2] and plane==h[3]
    print('03 original',len(code),'access units and',len(plane),'decoded planes match the R01 conform source')
    write(dict(original=str(orig),sha256=key['sha256'],preserve=str(h[0]),preserve_sha256=h[1],slices=len(code),decoded=len(plane),matched=True),'Opening03')
if __name__=='__main__':history()

