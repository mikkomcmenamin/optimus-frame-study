"""One-command replication. Provide the two local encodes, in release order."""
import argparse
import hashlib
from pathlib import Path
import sound
import compare
import waist

SOURCES = ['c879568cee8da0d9b8e490a8faf8b088017bcb3cf29124a09a12e17fddd881e4',
           'c2b4db1e498b8b04ce0a6270a8ad54b3662ad28c4e47055f07313b57e15b1bf9']

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('show', type=Path)
    parser.add_argument('match', type=Path)
    parser.add_argument('--out',type=Path,default=Path('replication'))
    parser.add_argument('--allow-other-encode',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for path,ref in zip((args.show,args.match),SOURCES):
        with path.open('rb') as file:
            digest=hashlib.file_digest(file,'sha256').hexdigest()
        if digest!=ref:
            if not args.allow_other_encode:
                parser.error('Different encode. Verify frame rate, resolution and alignment first.')
            print('Different input:',digest)
    sound.run(args.match,args.out)
    waist.run(args.show,args.out)
    compare.run(args.show,args.match,args.out)
    print('Wrote',args.out)

if __name__=='__main__':
    main()
