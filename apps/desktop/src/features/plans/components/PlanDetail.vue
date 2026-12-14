<script setup lang="ts">
import {computed,onBeforeUnmount,onMounted,ref} from 'vue'
import {listen} from '@tauri-apps/api/event'
import {isTauri,studyApi,engineCall} from '../../../shared/api'
import type {PlanDetailData} from '../../../shared/api/contracts'
import {navigate,reportError,statusLabel,makeRequestKey} from '../../../shared/ui'
import {usePlanNotebook} from '../../notes/composables/usePlanNotebook'
import SupplementCourses from '../../english/remediation/SupplementCourses.vue'
import PlanNotebook from '../../notes/components/PlanNotebook.vue'
import LeaveStudyDialog from '../../courses/components/LeaveStudyDialog.vue'
import {useSafeStudyExit} from '../../learning/composables/useSafeStudyExit'
import {listToolWindows,prepareTools,suspendTools,toolsEvent,type ToolWindowEntry} from '../../courses/dock/toolWindows'
const props=defineProps<{id:string}>()
const data=ref<PlanDetailData|null>(null),loading=ref(true),refreshing=ref(false),loadError=ref(false),view=ref<'courses'|'notes'|'supplement'>('courses'),windows=ref<ToolWindowEntry[]>([]),windowsReady=ref(false),windowStateError=ref(false),checkingWindows=ref(false)
const owner=computed(()=>windowsReady.value&&!checkingWindows.value&&!windows.value.some(w=>w.tool==='notes'&&w.context.planId===props.id))
const notebook=usePlanNotebook(computed(()=>props.id),owner)
const editing=ref(false),selectedCourse=ref(''),scheduledDate=ref(new Date().toLocaleDateString('en-CA')),newPriority=ref(1)
const groups=computed(()=>[
 {key:'PENDING',title:'待学习',caption:'按计划逐步推进',courses:data.value?.courses.filter(c=>c.learning_group==='PENDING'||!c.learning_group)||[]},
 {key:'COMPLETED',title:'已完成',caption:'学习已提交；批改、修正与复测继续保留',courses:data.value?.courses.filter(c=>c.learning_group==='COMPLETED')||[]},
 {key:'OTHER',title:'其他',caption:'暂缓或备用，不自动安排；可随时恢复',courses:data.value?.courses.filter(c=>c.learning_group==='OTHER')||[]}
])
const heldCourse=ref<{id:string;title:string}|null>(null),holdReason=ref('暂缓学习'),holdDialog=ref<HTMLDialogElement|null>(null)
async function beginHold(course:{id:string;title:string}){heldCourse.value=course;holdReason.value='暂缓学习';await import('vue').then(v=>v.nextTick());holdDialog.value?.showModal()}
async function confirmHold(){if(!heldCourse.value||!holdReason.value.trim())return;await mutate('COURSE_POSITION',{course_id:heldCourse.value.id,position:'OTHER',reason:holdReason.value});heldCourse.value=null}
const schedules=ref<{id:string;course_id:string;date:string;status:string}[]>([])
async function mutate(operation:string,values:Record<string,unknown>){
 if(!data.value||editing.value)return
 editing.value=true
 try{
  if(!await notebook.save())return
  await engineCall('plan.edit',{plan_line_id:props.id,expected_version:data.value.plan.version,idempotency_key:makeRequestKey('plan-edit'),operation,values})
  await load()
 }catch(cause){reportError(cause)}finally{editing.value=false}
}
async function reorder(id:string,direction:number){if(!data.value)return;const ids=data.value.courses.map(c=>c.id),i=ids.indexOf(id),j=i+direction;if(j<0||j>=ids.length)return;[ids[i],ids[j]]=[ids[j]!,ids[i]!];await mutate('REORDER',{course_ids:ids})}
let windowReadGeneration=0
async function syncToolWindows(){const token=++windowReadGeneration;checkingWindows.value=true;windowStateError.value=false;try{const next=await listToolWindows();if(token!==windowReadGeneration)return;windows.value=next;windowsReady.value=true;windowStateError.value=false}catch{if(token===windowReadGeneration){windowsReady.value=false;windowStateError.value=true}}finally{if(token===windowReadGeneration)checkingWindows.value=false}}
async function load(){const hasData=data.value!==null;loading.value=!hasData;refreshing.value=hasData;loadError.value=false;void syncToolWindows();try{const [nextData,nextSchedules]=await Promise.all([studyApi.planDetail(props.id),engineCall<{items:typeof schedules.value}>('plan.schedule.list',{plan_line_id:props.id})]);data.value=nextData;newPriority.value=nextData.plan.priority;schedules.value=nextSchedules.items}catch{loadError.value=true}finally{loading.value=false;refreshing.value=false}}
const exit=useSafeStudyExit({busy:()=>notebook.busy.value,hasProblem:()=>!!(notebook.pending.value||notebook.recovery.value||notebook.saveFailed.value),
 flush:async()=>{const peer=await prepareTools();return peer.ok&&await notebook.save()},retry:async()=>{await notebook.retry()},
 suspend:()=>{notebook.suspendAutosave();if(exit.dialog.value?.path==='close-window'){void suspendTools();window.dispatchEvent(new CustomEvent('studyflow-discard-close'))}}})
let offSaved:(()=>void)|undefined,offClosed:(()=>void)|undefined,offReady:(()=>void)|undefined,disposed=false
onMounted(async()=>{if(isTauri()){try{
 const saved=await listen<{planId?:string}>(toolsEvent.saved,async e=>{if(e.payload.planId===props.id&&!notebook.dirty.value&&!notebook.pending.value)await notebook.load()});if(disposed)saved();else offSaved=saved
 const closed=await listen(toolsEvent.closed,async()=>{await syncToolWindows()});if(disposed)closed();else offClosed=closed
 const ready=await listen<{tool:string;studyId:string;ok:boolean}>(toolsEvent.ready,async e=>{if(e.payload.tool==='notes')await syncToolWindows()});if(disposed)ready();else offReady=ready
}catch{}}await load()})
onBeforeUnmount(()=>{disposed=true;offSaved?.();offClosed?.();offReady?.()})
</script>
<template>
 <LeaveStudyDialog v-if="exit.dialog.value" :closing="exit.dialog.value.path==='close-window'" :reason="exit.dialog.value.reason" :retrying="exit.dialog.value.retrying" @retry="exit.retry" @discard="exit.finish(true,true)" @cancel="exit.finish(false)" @export="notebook.exportRecovery"/>
 <button class="back-button" @click="navigate('/plans')">← 我的计划</button>
 <div v-if="loading" class="loading-state" role="status" aria-live="polite">正在读取学习计划…</div>
 <template v-else-if="data">
   <div v-if="refreshing" class="loading-state" role="status" aria-live="polite">正在刷新计划…</div>
   <div v-if="loadError" class="error-state" role="alert"><p>计划刷新失败，当前仍显示上次成功读取的信息。</p><button class="secondary-button" @click="load">重试</button></div>
   <div class="detail-heading"><div><h2>{{data.plan.name}}</h2><p>{{data.plan.course_total}} 门课程 · {{data.plan.completed_courses}} 门课程已完成学习</p></div><button v-if="data.current_course" class="primary-button" @click="navigate('/course/'+data.current_course.id+'?plan='+props.id)">继续当前课程 →</button></div>
  <details class="plan-management"><summary>管理计划与安排</summary><div class="management-controls"><label>优先级 <input v-model.number="newPriority" type="number" min="1" max="100"/></label><button class="secondary-button" :disabled="editing" @click="mutate('UPDATE',{priority:newPriority})">保存优先级</button><button class="secondary-button" :disabled="editing" @click="mutate('UPDATE',{status:data.plan.status==='ACTIVE'?'PAUSED':'ACTIVE'})">{{data.plan.status==='ACTIVE'?'暂停计划':'恢复计划'}}</button><button v-if="data.plan.status!=='ARCHIVED'" class="text-button" :disabled="editing" @click="mutate('UPDATE',{status:'ARCHIVED'})">归档（保留全部记录）</button></div><div class="management-controls"><select v-model="selectedCourse" aria-label="选择安排课程"><option value="">选择课程</option><option v-for="c in data.courses" :key="c.id" :value="c.id">{{c.title}}</option></select><input v-model="scheduledDate" type="date" aria-label="安排日期"/><button class="secondary-button" :disabled="editing||!selectedCourse" @click="mutate('SCHEDULE',{course_id:selectedCourse,date:scheduledDate})">安排学习</button><button class="text-button" :disabled="editing||!selectedCourse" @click="mutate('UPDATE',{focus_course_id:selectedCourse})">设为当前重点</button></div><div v-for="item in schedules.filter(i=>i.status!=='CANCELLED')" :key="item.id" class="schedule-row"><span>{{item.date}} · {{data.courses.find(c=>c.id===item.course_id)?.title}}</span><button class="text-button" :disabled="editing" @click="mutate('RESCHEDULE',{schedule_id:item.id,date:scheduledDate})">顺延到所选日期</button><button class="text-button" :disabled="editing" @click="mutate('CANCEL_SCHEDULE',{schedule_id:item.id})">取消安排</button></div></details>
  <nav class="plan-view-tabs" aria-label="计划内容"><button :class="{selected:view==='courses'}" :aria-pressed="view==='courses'" @click="view='courses'">课程路径</button><button :class="{selected:view==='supplement'}" :aria-pressed="view==='supplement'" @click="view='supplement'">补充学习{{data.plan.supplement_total?' · '+data.plan.supplement_total:''}}</button><button :class="{selected:view==='notes'}" :aria-pressed="view==='notes'" @click="view='notes'">计划学习笔记</button></nav>
  <div v-if="view==='notes'" class="plan-notebook-view"><div v-if="checkingWindows||windowStateError" class="plan-window-state"><p v-if="windowStateError" class="error-state" role="alert">无法确认独立笔记窗口状态。为避免同时编辑，本页笔记暂时只读。</p><p v-else class="loading-state" role="status" aria-live="polite">正在确认独立笔记窗口状态…笔记暂时只读。</p><button class="secondary-button" :disabled="checkingWindows" @click="syncToolWindows">{{checkingWindows?'正在检查…':'重新检查'}}</button></div><PlanNotebook :notebook="notebook" :plan-title="data.plan.name" :blocked="!owner" :owner-check-state="checkingWindows?'checking':windowStateError?'unavailable':'ready'"/></div>
  <SupplementCourses v-else-if="view==='supplement'" :plan-id="props.id"/>
  <template v-else>
   <div class="progress-track" role="progressbar" aria-label="计划学习完成比例" :aria-valuenow="data.plan.progress_percent" aria-valuemin="0" aria-valuemax="100"><i :style="{width:data.plan.progress_percent+'%'}"/></div>
   <section v-for="group in groups" :key="group.key" class="plan-course-group" :data-course-group="group.key">
    <header class="plan-group-heading"><h3>{{group.title}} <span>{{group.courses.length}}</span></h3><p>{{group.caption}}</p></header>
    <ol class="path-list"><li v-for="course in group.courses" :key="course.id" :class="{current:course.id===data.current_course?.id}">
     <span class="path-marker">{{course.learning_group==='COMPLETED'?'✓':course.sequence}}</span>
     <div class="plan-course-copy"><span class="eyebrow" v-if="course.id===data.current_course?.id">当前推进课程</span><h4>{{course.title}}</h4><p v-if="course.summary" class="plan-course-summary">{{course.summary}}</p><p>{{course.knowledge_total}} 个知识点 · {{statusLabel(course.study_status||'NOT_STARTED')}} · 本轮通过 {{course.exercise_completed}}/{{course.exercise_total}}</p><p v-if="course.management_reason" class="plan-management-reason">{{course.management_reason}}</p></div>
     <div class="course-management"><div><button class="text-button" :disabled="editing" aria-label="课程上移" @click="reorder(course.id,-1)">↑</button><button class="text-button" :disabled="editing" aria-label="课程下移" @click="reorder(course.id,1)">↓</button></div><button v-if="course.learning_group==='OTHER'" class="text-button" :disabled="editing" @click="mutate('COURSE_POSITION',{course_id:course.id,position:'NORMAL'})">恢复到计划</button><button v-else class="text-button" :disabled="editing" @click="beginHold(course)">暂放其他</button><button class="secondary-button" @click="navigate('/course/'+course.id+'?plan='+props.id)">{{course.learning_submitted?'查看内容与反馈':course.learning_group==='OTHER'?'查看课程':'进入课程'}} →</button></div>
    </li></ol><p v-if="!group.courses.length" class="plan-group-empty">{{group.key==='PENDING'?'目前没有待学习课程':group.key==='COMPLETED'?'完成课程后会显示在这里':'没有暂缓或备用课程'}}</p>
   </section>
   <dialog v-if="heldCourse" ref="holdDialog" class="plan-hold-dialog surface-enter" aria-labelledby="plan-hold-title" @cancel="heldCourse=null"><h3 id="plan-hold-title">暂放到其他</h3><p>{{heldCourse.title}}</p><p class="muted">保留全部答案、笔记与批改记录。取消未来未执行安排，恢复后不会自动重建日程。</p><label>原因<textarea v-model="holdReason" maxlength="1000" rows="3" autofocus/></label><footer><button class="secondary-button" :disabled="editing" @click="heldCourse=null">取消</button><button class="primary-button" :disabled="editing||!holdReason.trim()" @click="confirmHold">确认移入</button></footer></dialog>
  </template>
 </template>
 <div v-else-if="loadError" class="empty-state" role="alert"><p>计划未能读取。</p><button class="secondary-button" @click="load">重试</button></div>
</template>
