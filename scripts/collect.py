"""One read-only OpenCLI query or one offline replay. No scoring, sorting or filtering."""
import argparse, datetime as dt, html, json, os, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse
COMMANDS = {
    'dy-hot':'douyin hashtag hot', 'dy-tag':'douyin hashtag search',
    'dy-search':'douyin search','dy-detail':'douyin detail','dy-author':'douyin user-videos',
    'wb-hot':'weibo hot','wb-search':'weibo search','xhs-search':'xiaohongshu search'
}

def rows(obj):
    if isinstance(obj,list): return obj
    if isinstance(obj,dict) and obj.get('ok') is not False and not obj.get('error'):
        for k in ('rows','items','objs','results','videos','list','data'):
            if isinstance(obj.get(k),(list,dict)): return rows(obj[k])
        if set(obj)&set('aweme_id name desc word title text sentence post_id url'.split()):return [obj]
    raise ValueError('错误或未知结果结构，请核对原始文件')

def execute(args):
    flags=[] if args==['doctor'] else ['-f','json']
    proc=subprocess.run(['opencli',*args,*flags],capture_output=True,timeout=80)
    try: obj=json.loads(proc.stdout)
    except ValueError: raise ValueError('无 JSON，请检查 opencli doctor 和站点登录状态')
    if proc.returncode or (isinstance(obj,dict) and obj.get('ok') is False):
        err=obj.get('error') if isinstance(obj,dict) else None
        raise ValueError(str(err.get('code','请求失败') if isinstance(err,dict) else '请求失败'))
    return obj,proc.stdout

def first(x,*keys):
    return next((x[k] for k in keys if x.get(k) is not None),'')
def cell(t):
    if isinstance(t,(dict,list)): t=json.dumps(t,ensure_ascii=False)
    return re.sub(r'([\\*_\[\]\x60|])',r'\\\1',html.escape(str(t))).replace('\n','<br>').replace('\r','')
def public(x):
    vid=str(x.get('aweme_id',''))
    if re.fullmatch(r'\d{15,21}',vid):return 'https://www.douyin.com/video/'+vid
    p=urlparse(str(first(x,'url','share_url')))
    if p.scheme!='https' or not any(p.hostname==h or (p.hostname or '').endswith('.'+h) for h in
            ('douyin.com','weibo.com','weibo.cn','xiaohongshu.com','xhslink.com')):return ''
    if re.search(r'[\s<>()\\]',p.path):return ''
    return 'https://'+p.hostname+p.path if p.path not in ('','/') else ''

def evidence(x):
    if 'segments' in x:return '转写或字幕记录'
    if 'post_id' in x and 'text' in x:return '评论'
    if 'desc' in x or 'title' in x or 'text' in x:return '发布正文或标题'
    return '榜单或话题'

def preview(items,source,label,stamp):
    lines=['# '+cell(source)+'　'+cell(label),'',cell(stamp)+'　共 '+str(len(items))+' 条，保持返回顺序。空白表示缺值。','',
           '|顺序|原名次|记录类型|原文或话题|作者|时间原值|接口指标|链接|','|---:|---:|---|---|---|---|---|---|']
    for pos,x in enumerate(items,1):
        if not isinstance(x,dict):x={'text':x}
        metrics=dict(x.get('metrics') or {}) if isinstance(x.get('metrics'),dict) else {}
        for k in 'hot_score heat hot_value view_count video_count likes plays shares comments digg share collect comment'.split():
            if k in x and x[k] is not None:metrics[k]=x[k]
        vals=[pos,first(x,'rank'),evidence(x),first(x,'sentence','word','name','desc','text','title'),
              first(x,'author'),first(x,'created','time','published_at','create_at'),
              ' / '.join(str(k)+' '+str(v) for k,v in metrics.items())]
        url=public(x)
        lines.append('|'+'|'.join(map(cell,vals))+'|'+('[打开]('+url+')' if url else '')+'|')
    for n,x in enumerate(items,1):
        if isinstance(x,dict) and x.get('segments'):
            lines.extend(['',f"### 第 {n} 条的转写时间段（秒）",''])
            for seg in x['segments']:
                lines.append('- '+cell(seg.get('start'))+'–'+cell(seg.get('end'))+'　'+cell(seg.get('text','')))
        if isinstance(x,dict) and x.get('top_comments'):
            lines.extend(['',f"### 第 {n} 条的评论",'',cell(x['top_comments'])])
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source',choices=[*COMMANDS,'doctor','replay'])
    p.add_argument('query',nargs='?',default='')
    p.add_argument('--limit',type=int)
    p.add_argument('--out',type=Path,default=Path('trending-words'))
    a=p.parse_args()
    os.umask(0o077)
    s=a.source
    now=dt.datetime.now().astimezone()
    if s=='doctor':
        d=execute(['doctor'])[0]
        d=d.get('data',d)
        print(json.dumps({k:d.get(k) for k in ('cliVersion','daemonRunning','extensionConnected','connectivity')},ensure_ascii=False))
        return 0 if d.get('extensionConnected') and (d.get('connectivity') or {}).get('ok') else 2
    if s=='replay':
        if not a.query or a.limit is not None:p.error('回放需要一个 JSON 文件，保留全部记录')
        src=Path(a.query)
        raw=src.read_bytes()
        obj=json.loads(raw)
        label=src.name
        stamp='历史回放，快照时间 '+str(obj.get('time','未知') if isinstance(obj,dict) else '未知')
        cmd=[]
    else:
        if a.query.startswith('-'):p.error('查询词不能作为选项传入')
        if not a.query.strip() and s not in ('dy-hot','wb-hot'):p.error('缺少关键词、作品标识或作者标识')
        if s=='wb-hot' and a.query:p.error('微博热搜不需要关键词')
        cmd=COMMANDS[s].split()
        if a.query:cmd.extend(['--keyword',a.query] if s in ('dy-hot','dy-tag') else [a.query])
        if a.limit is not None:
            if s=='dy-detail' or a.limit<1:p.error('该请求不支持此条数')
            cmd.extend(['--limit',str(a.limit)])
        cmd.extend(['--window','background'])
        obj,raw=execute(cmd)
        label=a.query
        stamp='采集于 '+now.isoformat(timespec='seconds')
    folder=a.out/(now.strftime('%Y%m%d-%H%M%S-%f')+'-'+s)
    folder.mkdir(parents=True,exist_ok=False,mode=0o700)
    (folder/'raw.json').write_bytes(raw)
    print(folder)
    items=rows(obj)
    (folder/'request.json').write_text(json.dumps(dict(mode=s,query=label,time=stamp,arguments=cmd,returned=len(items)),ensure_ascii=False,indent=2),encoding='utf8')
    (folder/'阅读.md').write_text(preview(items,s,label,stamp),encoding='utf8')
    print('返回记录',len(items))
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:
        print('未完成采集，不能当作零结果。',e,file=sys.stderr);sys.exit(2)
