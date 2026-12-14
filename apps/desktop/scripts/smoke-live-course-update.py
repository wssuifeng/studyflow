"""Exercise the material-refresh contract through native CLI and Engine on synthetic data."""
import argparse

import json
import os
from pathlib import Path
import subprocess
import tempfile


def verify(executable, root):
    workspace = root / 'workspace'
    workspace.mkdir()
    env = dict(os.environ, STUDYFLOW_WORKSPACE=str(workspace))
    def command(*args, error=None):
        result = subprocess.run([str(executable), *map(str,args), '--format', 'json'], env=env, cwd=workspace, capture_output=True, encoding='utf-8', timeout=60)
        body = json.loads(result.stdout or result.stderr)
        if error:
            assert result.returncode and body.get('error_code') == error, (args, body)
        else:
            assert result.returncode == 0 and body.get('ok', True), (args, body)
        return body
    def method(name, args, **kwargs):
        request = root / 'request.json'
        request.write_text(json.dumps(args), encoding='utf-8')
        return command('call', '--method', name, '--file', request, **kwargs)
    subprocess.run([str(executable), 'init'], cwd=workspace, env=env, check=True, capture_output=True)
    command('db-upgrade')
    command('plan', 'create', '--name', 'Synthetic')
    package = {'schema':'studyflow.course-package/3','package_id':'live-test','plan_line':'Synthetic','course':{'title':'Synthetic course'},'lessons':[{'id':'intro','title':'First','blocks':[{'id':'intro','type':'concept','title':'Intro','body':'Old material.'}], 'exercises':[{'id':f'q{i}','title':f'Q{i}','type':'SHORT_ANSWER','prompt':f'Question {i}?','requirements':'Explain.'} for i in (1,2)]}]}
    file = root / 'package.json'
    def store(): file.write_text(json.dumps(package),encoding='utf-8')
    store()
    cid = command('course','import-package','--file',file)['course_id']
    session = method('course.study.open',{'course_id':cid,'idempotency_key':'open-test'})
    sid = session['study']['id']
    lesson = session['lessons'][0]
    lid = lesson['id']
    q1,q2 = [q['id'] for q in lesson['exercises']]
    scope = {'study_session_id':sid,'lesson_id':lid}
    method('course.study.progress.save',{**scope,'progress_percent':48,'last_position':'{"scrollTop":38}','expected_version':session['study']['progress_version']})
    method('course.notes.save',{**scope,'text':'Note kept','expected_version':0,'idempotency_key':'note-test'})
    def answer(qid,key,**opts): return method('course.answers.draft.save',{'course_id':cid,'study_session_id':sid,'answers':[{'exercise_id':qid,'answer_text':'Original learner draft'}],'idempotency_key':key},**opts)
    answer(q1,'save-test')
    def read(): return method('course.study.get',{'study_session_id':sid})
    before=read()['lessons'][0]
    package['lessons'][0]['blocks'][0]['body']='Corrected `List<String>`.'
    package['lessons'][0]['exercises'][1]['prompt']='Updated unanswered question?'
    store()
    def args(rev):return ['--id',cid,'--file',file,'--expected-revision',str(rev)]
    def preview(rev,*policy):return command('course','update-preview',*args(rev),*policy)
    def apply(rev,p,key,*policy,error=None):return command('course','import-package',*args(rev),'--preview-hash',p['preview_hash'],'--idempotency-key',key,*policy,error=error)
    preserve=preview(1)
    assert preserve['can_apply'] and not preserve['reset_current_learning']
    apply(1,preserve,'wrong-policy','--progress-policy','reset',error='PREVIEW_CHANGED')
    receipt=apply(1,preserve,'apply-live')
    assert receipt==apply(1,preserve,'apply-live') and receipt['updated_study_session']==sid and not receipt['learning_state_reset']
    after=read(); new=after['lessons'][0]
    assert after['study']['is_current'] and after['course']['content_revision']==2 and not after['study']['source_changed']
    assert new['progress']==before['progress'] and new['exercises'][0]['draft']==before['exercises'][0]['draft'] and new['exercises'][0]['id']==q1
    assert method('submission.get',{'submission_id':new['exercises'][0]['draft']['id']})['answer_text']=='Original learner draft'
    assert 'List&lt;String&gt;' in new['rendered_html'] and new['exercises'][1]['prompt'].startswith('Updated') and new['exercises'][1]['id']!=q2
    assert method('course.notes.get',{'study_session_id':sid})['notes'][0]['text']=='Note kept'
    assert command('course','readback-check','--course',cid)['readback']=='current'
    answer(q2,'stale-question',error='INVALID_ARGUMENT')
    unchanged=preview(2); assert not unchanged['material_changed'] and apply(2,unchanged,'unchanged')['unchanged']
    q2new=new['exercises'][1]['id']; package['lessons'][0]['exercises'][1]['prompt']='Race with a draft?';store()
    race=preview(2); answer(q2new,'concurrent-draft'); apply(2,race,'race',error='PREVIEW_CHANGED'); blocked=preview(2)
    assert not blocked['can_apply'] and blocked['preserve_conflicts'][0]['exercise']=='intro:q2'
    apply(2,blocked,'blocked',error='COURSE_PROGRESS_CONFLICT')
    package['lessons'][0]['exercises'].pop();store();assert not preview(2)['can_apply']
    policy=['--progress-policy','reset']; reset=preview(2,*policy)
    assert reset['can_apply'] and reset['reset_current_learning']
    method('course.study.progress.save',{**scope,'progress_percent':55,'last_position':'{}','expected_version':read()['study']['progress_version']})
    apply(2,reset,'stale-reset',*policy,error='PREVIEW_CHANGED'); reset=preview(2,*policy)
    assert apply(2,reset,'explicit-reset',*policy)['reset_study_sessions']==[sid]
    assert not read()['study']['is_current'] and method('submission.get',{'submission_id':before['exercises'][0]['draft']['id']})['answer_text']=='Original learner draft'
    print('PASS: live material, progress and notes, intact draft, stale question, re-import replay, no-op, concurrent draft, incompatible deletion, explicit state-bound reset, frozen history.')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cli',required=True,type=Path); args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='studyflow-live-test-') as tmp: verify(args.cli.resolve(strict=True),Path(tmp))
