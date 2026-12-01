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

let staffPatients=[], staffClinicians=[], staffLinks=[], staffQuery='';
const isRole=role=>me&&me.role===role;
const clinicianName=id=>{const c=staffClinicians.find(x=>x.clinician_id===id);return c?(c.first_name+' '+c.last_name).trim():id;};

async function searchPatients(){staffPatients=(await api('/api/v1/patients?query='+encodeURIComponent(staffQuery))).results;}
async function loadStaff(){
 if(!me||!STAFF_ROLES.includes(me.role))return;
 await searchPatients();
 if(isRole('admin')){staffClinicians=(await api('/api/v1/clinicians')).results;staffLinks=(await api('/api/v1/care-team-links')).results;}
}

function renderStaff(){
 const heading=document.querySelector('#workspace .page-heading h1');
 heading.textContent=t(STAFF_ROLES.includes(me.role)?'patientsHeading':'exams');
 if(!STAFF_ROLES.includes(me.role))return;
 $('admin-create').hidden=$('admin-links').hidden=!isRole('admin');
 renderPatientResults();if(isRole('admin'))renderLinks();
}

function renderPatientResults(){
 const list=$('patient-results');list.replaceChildren();
 if(!staffPatients.length){list.append(el('p',t('noPatients'),'muted'));return;}
 for(const p of staffPatients){
  const row=el('article',undefined,'staff-row');row.dataset.patientId=p.patient_id;
  row.append(el('strong',p.first_name+' '+p.last_name),el('small',p.patient_id+' · '+(p.linked_clinician_ids.length?t('linkedTo')+': '+p.linked_clinician_ids.map(clinicianName).join(', '):t('notLinked'))));
  if(isRole('admin'))row.append(...assignControls(p));
  if(typeof staffRowActions==='function')row.append(...staffRowActions(p));
  list.append(row);
 }
}

function assignControls(p){
 const select=el('select');select.setAttribute('aria-label',t('chooseClinician'));
 select.append(el('option',t('chooseClinician')));select.options[0].value='';
 for(const c of staffClinicians){if(p.linked_clinician_ids.includes(c.clinician_id))continue;const o=el('option',clinicianName(c.clinician_id));o.value=c.clinician_id;select.append(o);}
 const button=el('button',t('assign'),'primary');
 button.onclick=()=>perform(button,async()=>{if(!select.value)throw Error('CLINICIAN_REQUIRED');
  await api('/api/v1/care-team-links',{method:'POST',body:JSON.stringify({patient_id:p.patient_id,clinician_id:select.value})});
  await loadStaff();render();notify(t('assigned'));});
 return [select,button];
}

function renderLinks(){
 const list=$('links-list');list.replaceChildren();
 if(!staffLinks.length){list.append(el('p',t('noLinks'),'muted'));return;}
 for(const l of staffLinks){const row=el('article',undefined,'staff-row');row.append(el('strong',l.patient_id+' → '+clinicianName(l.clinician_id)),el('span',t('linkState_'+l.state),'badge'),el('small',(l.clinic_id||'')+(l.created_at?' · '+date(l.created_at):'')));list.append(row);}
}

$('patient-search-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{staffQuery=$('ps-query').value.trim();await searchPatients();render();});};
$('patient-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
 const body={patient_id:$('np-id').value.trim()||'pac_'+crypto.randomUUID().replace(/-/g,'').slice(0,10),first_name:$('np-first').value.trim(),last_name:$('np-last').value.trim()};
 if($('np-document').value.trim())body.document_id=$('np-document').value.trim();
 if($('np-contact').value.trim())body.contact_email=$('np-contact').value.trim();
 const created=await api('/api/v1/patients',{method:'POST',body:JSON.stringify(body)});
 $('patient-form').reset();staffQuery='';$('ps-query').value='';await loadStaff();render();
 notify(t('patientCreated')+' ('+created.patient_id+')');
 if(typeof afterPatientCreated==='function')afterPatientCreated(created);});};

// Al salir no quedan datos de pacientes del perfil anterior en pantalla.
$('logout').addEventListener('click',()=>{staffPatients=[];staffClinicians=[];staffLinks=[];staffQuery='';$('ps-query').value='';$('patient-form').reset();$('patient-results').replaceChildren();$('links-list').replaceChildren();});
$('enter-admin').onclick=e=>enterDemo('admin',e.currentTarget);
$('enter-operator').onclick=e=>enterDemo('operator',e.currentTarget);

translate();
