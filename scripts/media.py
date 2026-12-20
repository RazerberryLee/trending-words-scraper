"""Create time-indexed frame samples and complete mono audio from a local clip."""
import argparse, json, os, subprocess, datetime
from pathlib import Path
from fractions import Fraction
def main():
    p=argparse.ArgumentParser()
    p.add_argument('file',type=Path)
    p.add_argument('--fps',required=True,type=Fraction,help='Sampling frames per second, e.g. 1/2 or 2')
    p.add_argument('--out',type=Path,default=Path('trending-words'))
    a=p.parse_args()
    os.umask(0o077)
    if not a.file.is_file() or a.fps<=0:p.error('需要本地视频文件和正采样帧率')
    src=['-v','error','-protocol_whitelist','file','-i',str(a.file.resolve())]
    info=json.loads(subprocess.check_output(['ffprobe',*src,'-show_entries','format=duration:stream=codec_type,start_time','-of','json']))
    kinds={s['codec_type'] for s in info['streams']}
    if 'video' not in kinds:p.error('未找到画面轨')
    out=a.out/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-media')
    out.mkdir(parents=True,mode=0o700)
    cmd=['ffmpeg','-nostdin','-n',*src,'-map','0:v:0','-vf',
         "fps="+str(a.fps)+":round=up,scale='min(960,iw)':-2",'-q:v','2',str(out/'%07d.jpg')]
    if 'audio' in kinds:cmd+=['-map','0:a:0','-ac','1','-ar','16000',str(out/'audio.wav')]
    subprocess.run(cmd,check=True)
    files=sorted(out.glob('*.jpg'))
    if not files:raise ValueError('未抽到画面，请提高采样帧率或直接查看原文件')
    info.update(source=a.file.name,sampling_fps=str(a.fps),audio='audio.wav' if 'audio' in kinds else None,
                approximate_seconds={f.name:float(n/a.fps) for n,f in enumerate(files)})
    (out/'index.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print(out,len(files),'frames',info['audio'])
if __name__=='__main__':main()
