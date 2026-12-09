// Interfaz mínima (stopgap) para la demo del 12-12: admin, operador y carga del profesional.
// JS plano, mismo patrón que app.js: textos solo por copy/t() (es/en), colores por variables CSS.
Object.assign(copy.es,{admin:'Administración',operator:'Operador',enterAdmin:'Entrar como administración',enterOperator:'Entrar como operador',adminEntryHint:'Registra pacientes y asígnalos a un profesional.',operatorEntryHint:'Carga exámenes externos indicando el centro de origen.',adminDelivery:'Registra pacientes, búscalos y asígnalos a un profesional de esta clínica.',operatorDelivery:'Busca al paciente y carga su examen externo indicando el centro de origen.',stopgapNote:'Interfaz mínima provisoria para la demostración: funcional, no es el diseño final.',
 patientsHeading:'Pacientes',createPatientTitle:'Registrar paciente',firstName:'Nombre',lastName:'Apellido',documentId:'RUT o documento (opcional)',contactEmail:'Correo de contacto (opcional)',patientIdOptional:'Identificador interno (opcional)',patientIdHint:'Si lo dejas vacío se genera uno automáticamente.',createPatient:'Registrar paciente',patientCreated:'Paciente registrado. Ahora puedes asignarlo a un profesional.',
 searchPatientsTitle:'Buscar pacientes',searchPatientsLabel:'Nombre, apellido o RUT',searchAction:'Buscar',noPatients:'No hay pacientes que coincidan en esta clínica.',linkedTo:'Profesional asignado',notLinked:'Sin profesional asignado',chooseClinician:'Elige un profesional',assign:'Asignar',assigned:'Paciente asignado al profesional.',
 linksTitle:'Vínculos paciente–profesional',linksHint:'Solo profesionales de esta clínica. El profesional verá al paciente apenas exista el vínculo.',noLinks:'Todavía no hay vínculos.',linkState_active:'Activo',
 PATIENT_NOT_FOUND:'El paciente no existe en esta clínica o no está disponible para este perfil.',CLINICIAN_NOT_FOUND:'El profesional no existe en esta clínica.',PATIENT_ALREADY_EXISTS:'Ya existe un paciente con ese identificador en esta clínica.',LINK_ALREADY_EXISTS:'Ese paciente ya está asignado a ese profesional.',ORIGIN_NOT_ALLOWED:'Este perfil no puede registrar exámenes con ese origen.',CLINICIAN_REQUIRED:'Elige un profesional antes de asignar.'});
Object.assign(copy.en,{admin:'Administration',operator:'Operator',enterAdmin:'Enter as administration',enterOperator:'Enter as operator',adminEntryHint:'Register patients and assign them to a clinician.',operatorEntryHint:'Upload external exams and record the originating centre.',adminDelivery:'Register patients, search them and assign them to a clinician of this clinic.',operatorDelivery:'Find the patient and upload their external exam with the originating centre.',stopgapNote:'Minimal interim interface for the demonstration: functional, not the final design.',
 patientsHeading:'Patients',createPatientTitle:'Register patient',firstName:'First name',lastName:'Last name',documentId:'National ID (optional)',contactEmail:'Contact email (optional)',patientIdOptional:'Internal identifier (optional)',patientIdHint:'Leave it empty to generate one automatically.',createPatient:'Register patient',patientCreated:'Patient registered. You can now assign them to a clinician.',
 searchPatientsTitle:'Search patients',searchPatientsLabel:'First name, last name or national ID',searchAction:'Search',noPatients:'No matching patients in this clinic.',linkedTo:'Assigned clinician',notLinked:'No clinician assigned',chooseClinician:'Choose a clinician',assign:'Assign',assigned:'Patient assigned to the clinician.',
 linksTitle:'Patient–clinician links',linksHint:'Only clinicians of this clinic. The clinician sees the patient as soon as the link exists.',noLinks:'No links yet.',linkState_active:'Active',
 PATIENT_NOT_FOUND:'The patient does not exist in this clinic or is not available to this profile.',CLINICIAN_NOT_FOUND:'The clinician does not exist in this clinic.',PATIENT_ALREADY_EXISTS:'A patient with that identifier already exists in this clinic.',LINK_ALREADY_EXISTS:'That patient is already assigned to that clinician.',ORIGIN_NOT_ALLOWED:'This profile cannot record exams with that origin.',CLINICIAN_REQUIRED:'Choose a clinician before assigning.'});

Object.assign(copy.es,{originCenter:'Centro de origen',staffFileLimits:'PDF, PNG, JPG o MP4 · máximo 4 MB · la radiografía debe ser PNG o JPG · solo documentos ficticios.',uploadExternal:'Cargar examen externo',uploadExternalHint:'El examen queda registrado como externo, con el centro que lo emitió. Este perfil no registra exámenes internos.',chooseUploadPatient:'Busca al paciente y elige “Cargar examen”.',uploadFor:'Cargar examen',uploadedFor:'Examen cargado para',CENTER_REQUIRED:'Indica el centro de origen del examen externo.',XRAY_IMAGE_REQUIRED:'Una radiografía debe ser una imagen PNG o JPG.',PATIENT_REQUIRED:'Elige el paciente del examen.',staffUploaded:'Examen cargado. Lo verá el profesional asignado al paciente.',uploadInternal:'Subir examen propio (interno)',uploadInternalHint:'Examen realizado en esta clínica (por ejemplo, tu evaluación kinesiológica) para uno de tus pacientes vinculados.',noLinkedPatients:'No tienes pacientes vinculados todavía.',clinicianUploaded:'Examen interno cargado. Ya aparece en tu lista de archivos.',accessCodeLabel:'¿Te registraron en la clínica? Ingresa con tu código de acceso',accessCodeEnter:'Entrar con código',issueCode:'Código de acceso',accessCodeOnce:'Código de acceso del paciente. Se muestra una sola vez: entrégaselo ahora. Generar otro invalida este.',accessCodeExpires:'Vence',INVALID_ACCESS_CODE:'El código no es válido o ya venció. Pide uno nuevo a la clínica.'});
Object.assign(copy.en,{originCenter:'Originating centre',staffFileLimits:'PDF, PNG, JPG or MP4 · up to 4 MB · an X-ray must be PNG or JPG · fictional documents only.',uploadExternal:'Upload external exam',uploadExternalHint:'The exam is recorded as external, with the centre that issued it. This profile does not record internal exams.',chooseUploadPatient:'Search the patient and choose “Upload exam”.',uploadFor:'Upload exam',uploadedFor:'Exam uploaded for',CENTER_REQUIRED:'Enter the originating centre of the external exam.',XRAY_IMAGE_REQUIRED:'An X-ray must be a PNG or JPG image.',PATIENT_REQUIRED:'Choose the exam patient.',staffUploaded:'Exam uploaded. The patient’s assigned clinician will see it.',uploadInternal:'Upload own exam (internal)',uploadInternalHint:'Exam performed at this clinic (for example, your kinesiology assessment) for one of your linked patients.',noLinkedPatients:'You have no linked patients yet.',clinicianUploaded:'Internal exam uploaded. It now appears in your file list.',accessCodeLabel:'Registered by the clinic? Sign in with your access code',accessCodeEnter:'Sign in with code',issueCode:'Access code',accessCodeOnce:'Patient access code. It is shown only once: hand it over now. Issuing another one invalidates it.',accessCodeExpires:'Expires',INVALID_ACCESS_CODE:'The code is invalid or has expired. Ask the clinic for a new one.'});

let staffPatients=[], staffClinicians=[], staffLinks=[], staffQuery='', uploadTarget=null, staffUploadKey='', recentUploads=[];
// Lo que cada rol puede cargar desde la interfaz (el backend lo vuelve a exigir).
const UPLOAD_ORIGIN={operator:'external',clinician:'internal'};
let clinicianPatients=[], issuedCode=null;
const isRole=role=>me&&me.role===role;
const clinicianName=id=>{const c=staffClinicians.find(x=>x.clinician_id===id);return c?(c.first_name+' '+c.last_name).trim():id;};
const staffFileTypes='.pdf,.png,.jpg,.jpeg,.mp4';
const xrayFileTypes='.png,.jpg,.jpeg';
const staffUploadButton=$('staff-upload-form').querySelector('button[type="submit"]');
let staffUploadPending=false;
copy.es.noAvailableClinicians='No hay profesionales disponibles para asignar.';
copy.en.noAvailableClinicians='No clinicians available to assign.';

function updateStaffUploadControls(){
 const hasPatient=isRole('clinician')?Boolean($('su-patient').value):Boolean(uploadTarget);
 for(const id of ['su-center','su-type','su-file'])$(id).disabled=!hasPatient||staffUploadPending;
 $('su-patient').disabled=staffUploadPending||!clinicianPatients.length;
 $('su-file').accept=$('su-type').value==='xray_image'?xrayFileTypes:staffFileTypes;
 staffUploadButton.disabled=!hasPatient||staffUploadPending;
}

function clearStaffUploadDraft(){
 $('su-file').value='';
 $('su-center').value='';
 staffUploadKey='';
 clearNotice();
}

async function searchPatients(){staffPatients=(await api('/api/v1/patients?query='+encodeURIComponent(staffQuery))).results;}
async function loadStaff(){
 if(!me)return;
 if(isRole('clinician')){clinicianPatients=await api('/api/patients');return;}
 if(!STAFF_ROLES.includes(me.role))return;
 await searchPatients();
 if(isRole('admin')){staffClinicians=(await api('/api/v1/clinicians')).results;staffLinks=(await api('/api/v1/care-team-links')).results;}
}

function renderStaff(){
 const heading=document.querySelector('#workspace .page-heading h1');
 heading.textContent=t(STAFF_ROLES.includes(me.role)?'patientsHeading':'exams');
 // El clínico usa solo la tarjeta de carga; el paciente no ve nada de este espacio.
 $('staff-workspace').hidden=isRole('patient');$('patient-search').hidden=isRole('clinician');
 if(isRole('clinician')){$('admin-create').hidden=$('admin-links').hidden=true;renderStaffUpload();return;}
 if(!STAFF_ROLES.includes(me.role))return;
 $('admin-create').hidden=$('admin-links').hidden=!isRole('admin');
 renderPatientResults();if(isRole('admin'))renderLinks();renderStaffUpload();
}

function staffRowActions(p){
 if(!isRole('operator'))return [];
 const b=el('button',t('uploadFor'));
 b.onclick=()=>{
  if(staffUploadPending)return;
  if(uploadTarget?.patient_id!==p.patient_id)clearStaffUploadDraft();
  uploadTarget=p;
  renderStaffUpload();
  $('su-center').focus();
 };
 return [b];
}

function renderStaffUpload(){
 const origin=UPLOAD_ORIGIN[me.role];$('staff-upload').hidden=!origin;if(!origin)return;
 $('staff-upload-title').textContent=t(origin==='external'?'uploadExternal':'uploadInternal');
 $('staff-upload-hint').textContent=t(origin==='external'?'uploadExternalHint':'uploadInternalHint');
 $('su-center-field').hidden=origin!=='external';
 $('su-patient-field').hidden=!isRole('clinician');
 const name=$('su-patient-name');name.hidden=isRole('clinician');
 name.textContent=uploadTarget?t('patient')+': '+uploadTarget.first_name+' '+uploadTarget.last_name+' · '+uploadTarget.patient_id:t('chooseUploadPatient');
 if(isRole('clinician')){const select=$('su-patient'),current=select.value;select.replaceChildren();
  if(!clinicianPatients.length){const o=el('option',t('noLinkedPatients'));o.value='';select.append(o);}
  for(const p of clinicianPatients){const o=el('option',p.first_name+' '+p.last_name+' · '+p.patient_id);o.value=p.patient_id;select.append(o);}
  if(clinicianPatients.some(p=>p.patient_id===current))select.value=current;
  else if(current)clearStaffUploadDraft();}
 updateStaffUploadControls();
 const list=$('staff-uploads');list.replaceChildren();
 for(const u of recentUploads){const row=el('article',undefined,'staff-row');row.append(el('strong',u.filename),el('span',t('docType_'+(u.document_type||'clinical_document')),'badge'),el('small',t('uploadedFor')+' '+u.patient_id+(u.origin_center?' · '+u.origin_center:'')+' · '+date(u.created_at)));list.append(row);}
}

function mediaTypeOf(file){return file.type||({pdf:'application/pdf',png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',mp4:'video/mp4'}[file.name.split('.').pop().toLowerCase()]||'application/octet-stream');}

$('su-patient').onchange=()=>{clearStaffUploadDraft();updateStaffUploadControls();};
$('su-type').onchange=()=>{staffUploadKey='';clearNotice();updateStaffUploadControls();};
$('su-center').oninput=$('su-file').onchange=()=>{staffUploadKey='';clearNotice();};
$('staff-upload-form').onsubmit=async e=>{
 e.preventDefault();
 if(staffUploadPending)return;
 const session=me;
 staffUploadPending=true;
 updateStaffUploadControls();
 try{
  await perform(e.submitter,async()=>{
   const origin=UPLOAD_ORIGIN[session.role];
   const file=$('su-file').files[0],type=$('su-type').value;
   const patientId=origin==='internal'?$('su-patient').value:uploadTarget?.patient_id;
   if(!patientId)throw Error('PATIENT_REQUIRED');
   if(!file)throw Error('EMPTY_FILE');
   if(file.size>4*1024*1024)throw Error('FILE_TOO_LARGE');
   const media=mediaTypeOf(file);
   if(type==='xray_image'&&!['image/png','image/jpeg'].includes(media))throw Error('XRAY_IMAGE_REQUIRED');
   const headers={
    'Content-Type':media,
    'X-File-Name':encodeURIComponent(file.name),
    'X-Exam-Origin':origin,
    'X-Document-Type':type,
   };
   if(origin==='external'){
    const center=$('su-center').value.trim();
    if(center.length<2)throw Error('CENTER_REQUIRED');
    headers['X-Origin-Center']=encodeURIComponent(center);
   }
   staffUploadKey=staffUploadKey||crypto.randomUUID();
   headers['Idempotency-Key']=staffUploadKey;
   const doc=await api('/api/v1/patients/'+encodeURIComponent(patientId)+'/exam-documents',{method:'POST',headers,body:file});
   if(me!==session)return;
   staffUploadKey='';
   $('staff-upload-form').reset();
   if(origin==='internal')$('su-patient').value=patientId;
   recentUploads=[doc,...recentUploads].slice(0,5);
   if(origin==='internal')await refresh();else render();
   if(me===session)notify(t(origin==='internal'?'clinicianUploaded':'staffUploaded'));
  });
 }finally{
  staffUploadPending=false;
  updateStaffUploadControls();
 }
};

function renderPatientResults(){
 const list=$('patient-results');list.replaceChildren();
 if(!staffPatients.length){list.append(el('p',t('noPatients'),'muted'));return;}
 for(const p of staffPatients){
  const row=el('article',undefined,'staff-row');row.dataset.patientId=p.patient_id;
  row.append(el('strong',p.first_name+' '+p.last_name),el('small',p.patient_id+' · '+(p.linked_clinician_ids.length?t('linkedTo')+': '+p.linked_clinician_ids.map(clinicianName).join(', '):t('notLinked'))));
  if(isRole('admin')){row.append(...assignControls(p),codeButton(p));if(issuedCode&&issuedCode.patient_id===p.patient_id)row.append(codeBox());}
  if(typeof staffRowActions==='function')row.append(...staffRowActions(p));
  list.append(row);
 }
}

function assignControls(p){
 const select=el('select');select.setAttribute('aria-label',t('chooseClinician'));
 select.append(el('option',t('chooseClinician')));select.options[0].value='';
 for(const c of staffClinicians){if(p.linked_clinician_ids.includes(c.clinician_id))continue;const o=el('option',clinicianName(c.clinician_id));o.value=c.clinician_id;select.append(o);}
 const button=el('button',t('assign'),'primary');
 select.disabled=select.options.length===1;
 if(select.disabled)select.options[0].textContent=t('noAvailableClinicians');
 button.disabled=true;
 select.onchange=()=>{button.disabled=!select.value;};
 button.onclick=()=>perform(button,async()=>{if(!select.value)throw Error('CLINICIAN_REQUIRED');
  await api('/api/v1/care-team-links',{method:'POST',body:JSON.stringify({patient_id:p.patient_id,clinician_id:select.value})});
  await loadStaff();render();notify(t('assigned'));});
 return [select,button];
}

function codeButton(p){
 const b=el('button',t('issueCode'));
 b.onclick=()=>perform(b,async()=>{issuedCode=await api('/api/v1/patients/'+encodeURIComponent(p.patient_id)+'/access-code',{method:'POST'});render();});
 return b;
}
function codeBox(){
 const box=el('div',undefined,'note');box.style.flexBasis='100%';
 box.append(el('p',t('accessCodeOnce')),el('div',issuedCode.access_code,'secret'),el('small',t('accessCodeExpires')+': '+date(issuedCode.expires_at)));
 return box;
}

function renderLinks(){
 const list=$('links-list');list.replaceChildren();
 if(!staffLinks.length){list.append(el('p',t('noLinks'),'muted'));return;}
 for(const l of staffLinks){const row=el('article',undefined,'staff-row');row.append(el('strong',l.patient_id+' → '+clinicianName(l.clinician_id)),el('span',t('linkState_'+l.state),'badge'),el('small',(l.clinic_id||'')+(l.created_at?' · '+date(l.created_at):'')));list.append(row);}
}

$('patient-search-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{issuedCode=null;staffQuery=$('ps-query').value.trim();await searchPatients();render();});};
$('patient-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
 const body={patient_id:$('np-id').value.trim()||'pac_'+crypto.randomUUID().replace(/-/g,'').slice(0,10),first_name:$('np-first').value.trim(),last_name:$('np-last').value.trim()};
 if($('np-document').value.trim())body.document_id=$('np-document').value.trim();
 if($('np-contact').value.trim())body.contact_email=$('np-contact').value.trim();
 const created=await api('/api/v1/patients',{method:'POST',body:JSON.stringify(body)});
 $('patient-form').reset();staffQuery='';$('ps-query').value='';await loadStaff();render();
 notify(t('patientCreated')+' ('+created.patient_id+')');
 if(typeof afterPatientCreated==='function')afterPatientCreated(created);});};

// Al salir no quedan datos de pacientes del perfil anterior en pantalla.
$('code-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
 const result=await api('/api/session/access-code',{method:'POST',body:JSON.stringify({access_code:$('access-code').value.trim()})});
 $('code-form').reset();token=result.access_token;me=await api('/api/me');await refresh();syncProfileView();});};

$('logout').addEventListener('click',()=>{clinicianPatients=[];issuedCode=null;$('code-form').reset();staffPatients=[];staffClinicians=[];staffLinks=[];staffQuery='';uploadTarget=null;staffUploadKey='';recentUploads=[];$('staff-upload-form').reset();$('staff-uploads').replaceChildren();$('ps-query').value='';$('patient-form').reset();$('patient-results').replaceChildren();$('links-list').replaceChildren();});
$('enter-admin').onclick=e=>enterDemo('admin',e.currentTarget);
$('enter-operator').onclick=e=>enterDemo('operator',e.currentTarget);

translate();
