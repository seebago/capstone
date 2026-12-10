// Interfaz de staff y paneles laterales (profesional, operador, administrador).
// JS plano, mismo patrón que app.js: textos solo por copy/t() (es/en), colores por variables CSS.
Object.assign(copy.es,{
  admin:'Administración',operator:'Operador',enterAdmin:'Entrar como administración',enterOperator:'Entrar como operador',
  adminEntryHint:'Registra pacientes y asígnalos a un profesional.',operatorEntryHint:'Carga exámenes externos indicando el centro de origen.',
  adminDelivery:'Administra pacientes, médicos y vínculos de esta clínica. Cada acción queda registrada en auditoría.',
  operatorDelivery:'Busca pacientes y carga sus exámenes externos indicando el centro de origen.',
  stopgapNote:'Interfaz mínima provisoria para la demostración: funcional, no es el diseño final.',
  patientsHeading:'Pacientes',cliniciansHeading:'Médicos',linksHeading:'Vínculos',uploadExamsHeading:'Subir exámenes',
  createPatientTitle:'Registrar paciente',firstName:'Nombre',lastName:'Apellido',documentId:'RUT o documento (opcional)',
  contactEmail:'Correo de contacto (opcional)',patientIdOptional:'Identificador interno (opcional)',
  patientIdHint:'Si lo dejas vacío se genera uno automáticamente.',createPatient:'Registrar paciente',
  patientCreated:'Paciente registrado. Ahora puedes asignarlo a un profesional.',
  searchPatientsTitle:'Buscar pacientes',searchPatientsLabel:'Nombre, apellido, ID, correo o RUT',searchAction:'Buscar',
  noPatients:'No hay pacientes que coincidan en esta clínica.',linkedTo:'Profesional asignado',notLinked:'Sin profesional asignado',
  chooseClinician:'Elige un profesional',choosePatient:'Elige un paciente',assign:'Asignar',assigned:'Paciente asignado al profesional.',
  linksTitle:'Vínculos paciente–profesional',linksHint:'Solo profesionales de esta clínica. El profesional verá al paciente apenas exista el vínculo.',
  noLinks:'Todavía no hay vínculos.',linkState_active:'Activo',
  PATIENT_NOT_FOUND:'El paciente no existe en esta clínica o no está disponible para este perfil.',
  CLINICIAN_NOT_FOUND:'El profesional no existe en esta clínica.',
  PATIENT_ALREADY_EXISTS:'Ya existe un paciente con ese identificador en esta clínica.',
  LINK_ALREADY_EXISTS:'Ese paciente ya está asignado a ese profesional.',
  ORIGIN_NOT_ALLOWED:'Este perfil no puede registrar exámenes con ese origen.',
  CLINICIAN_REQUIRED:'Elige un profesional antes de asignar.',
  originCenter:'Centro de origen',staffFileLimits:'PDF, PNG, JPG o MP4 · máximo 4 MB · la radiografía debe ser PNG o JPG · solo documentos ficticios.',
  uploadExternal:'Cargar examen externo',uploadExternalHint:'El examen queda registrado como externo, con el centro que lo emitió. Este perfil no registra exámenes internos.',
  chooseUploadPatient:'Selecciona un paciente desde “Pacientes” para cargar su examen.',uploadFor:'Cargar examen',uploadedFor:'Examen cargado para',
  CENTER_REQUIRED:'Indica el centro de origen del examen externo.',XRAY_IMAGE_REQUIRED:'Una radiografía debe ser una imagen PNG o JPG.',
  PATIENT_REQUIRED:'Elige el paciente del examen.',staffUploaded:'Examen cargado. Lo verá el profesional asignado al paciente.',
  uploadInternal:'Subir examen propio (interno)',uploadInternalHint:'Examen realizado en esta clínica (por ejemplo, tu evaluación kinesiológica) para uno de tus pacientes vinculados.',
  noLinkedPatients:'No tienes pacientes vinculados todavía.',clinicianUploaded:'Examen interno cargado. Ya aparece en tu lista de archivos.',
  accessCodeLabel:'¿Te registraron en la clínica? Ingresa con tu código de acceso',accessCodeEnter:'Entrar con código',
  issueCode:'Código de acceso',accessCodeOnce:'Código de acceso del paciente. Se muestra una sola vez: entrégaselo ahora. Generar otro invalida este.',
  accessCodeExpires:'Vence',INVALID_ACCESS_CODE:'El código no es válido o ya venció. Pide uno nuevo a la clínica.',
  clinicianMenu:'Panel profesional',operatorMenu:'Panel operador',adminMenu:'Panel administrador',
  clinicianPatientsTitle:'Pacientes vinculados',clinicianPatientsHint:'Busca un paciente y selecciónalo para revisar sus exámenes.',
  clinicianPatientPlaceholder:'Escribe nombre, apellido, ID o RUT...',selectedPatientEyebrow:'Perfil de paciente seleccionado',
  viewPatientExams:'Ver exámenes',changePatient:'Cambiar paciente',showAllPatients:'Ver todos los exámenes',
  patientExamCountOne:'1 examen',patientExamCountMany:'exámenes',noMatchingClinicianPatients:'No se encontraron pacientes vinculados con esa búsqueda.',
  searchCliniciansLabel:'Buscar médico por nombre, ID o correo',noClinicians:'No hay médicos que coincidan en esta clínica.',
  colPatient:'Paciente',colIdRut:'ID / RUT',colState:'Estado',colDetail:'Detalle',colClinician:'Médico',colClinic:'Clínica',colPatientsCount:'Pacientes',
  stateActive:'Activo',stateBlocked:'Bloqueado',btnEdit:'Editar',btnBlock:'Bloquear',btnUnblock:'Desbloquear',btnDelete:'Eliminar',
  btnSaveChanges:'Guardar cambios',btnCancel:'Cancelar',patientUpdated:'Datos del paciente actualizados y registrados en auditoría.',
  patientBlocked:'Paciente bloqueado y registrado en auditoría.',patientUnblocked:'Paciente desbloqueado y registrado en auditoría.',
  patientDeleted:'Paciente ocultado de la vista (conservado en base de datos y registrado en auditoría).',
  confirmSoftDelete:'¿Ocultar este paciente del sistema? Su información permanecerá guardada en MongoDB y la acción quedará en auditoría.',
  lblEmail:'Correo',lblRut:'RUT / Documento',lblCreated:'Registrado',lblClinic:'Clínica',lblSpecialties:'Especialidades',lblValidated:'Validado',
  lblLinkId:'ID del vínculo',lblAssignedPatients:'Pacientes asignados',noneLabel:'Sin especificar',yesLabel:'Sí',noLabel:'No',
  loginHeading:'Iniciar sesión',loginRoleHint:'Selecciona tu perfil e ingresa tus credenciales.',
  phoneLabel:'Número de teléfono',phoneVerifyHint:'Verificaremos si tu número está invitado o registrado en la clínica.',
  verifyPhoneBtn:'Verificar número',changePhoneBtn:'Cambiar número',emailLabel:'Correo electrónico',passwordLabel:'Contraseña',
  createPasswordLabel:'Crea tu contraseña (mínimo 4 caracteres)',activateAndEnter:'Activar cuenta e iniciar sesión',
  patientStatusRegistered:'Número verificado · cuenta registrada. Ingresa tu contraseña para continuar.',
  patientStatusInvited:'Código verificado · crea tu contraseña para activar tu acceso.',
  enterInvitationHint:'Tu número está invitado. Ingresa el código de invitación de 2 horas entregado por la clínica.',
  invitationCodeLabel:'Código de invitación',verifyInvitationBtn:'Verificar código',
  INVALID_INVITATION_CODE:'El código de invitación es incorrecto o ya fue utilizado.',
  INVITATION_CODE_EXPIRED:'El código de invitación caducó (dura 2 horas). Solicita uno nuevo a la clínica.',
  PHONE_REQUIRED:'El paciente debe tener un número de teléfono registrado para generar un código de invitación.',
  issueInvitationBtn:'Código invitación (2h)',invitationCodeGenerated:'Código de invitación generado (válido por 2 horas)',
  invitationExpires2h:'Válido por 2 horas · vence',
  staffLoginSubtitle_clinician:'Acceso para Médico con correo y contraseña.',
  staffLoginSubtitle_admin:'Acceso para Administrador con correo y contraseña.',
  staffLoginSubtitle_operator:'Acceso para Operador con correo y contraseña.',
  contactPhone:'Teléfono de acceso (invitación)',lblPhone:'Teléfono',
  PATIENT_NOT_INVITED:'Este número no está invitado ni registrado en la clínica.',
  ACCOUNT_BLOCKED:'Esta cuenta se encuentra bloqueada. Contacta a administración.',
  PASSWORD_NOT_SET:'Debes crear tu contraseña primero para activar esta cuenta.',
  PHONE_ALREADY_EXISTS:'Ya existe un usuario registrado con ese número de teléfono.',
  profileMenu:'Perfil',signOut:'Cerrar sesión',lblName:'Nombre',lblAge:'Edad',yearsOld:'años',notRegistered:'No registrada',
  backToRoles:'← Volver a perfiles',
  roleLoginTitle_patient:'Acceso Paciente',roleLoginTitle_clinician:'Acceso Profesional',
  roleLoginTitle_admin:'Acceso Administración',roleLoginTitle_operator:'Acceso Operador',
  registerPanelTitle:'Panel de registro',registerPanelHint:'Registra un nuevo paciente, médico u operador. Toda alta queda guardada en MongoDB y auditoría.',
  birthDateLabel:'Fecha de nacimiento (opcional)',initialPasswordLabel:'Contraseña inicial (mín. 6)',specialtyLabel:'Especialidad (opcional)',
  createClinicianBtn:'Registrar médico',createOperatorBtn:'Registrar operador',
  clinicianCreated:'Médico registrado con acceso JWT y guardado en auditoría.',
  operatorCreated:'Operador registrado con acceso JWT y guardado en auditoría.',
  EMAIL_ALREADY_EXISTS:'Ya existe una cuenta registrada con ese correo electrónico.',
  CLINICIAN_ALREADY_EXISTS:'Ya existe un médico con ese identificador en esta clínica.',
  OPERATOR_NOT_FOUND:'El operador no existe en esta clínica.',
  operatorsHeading:'Operadores',searchOperatorsLabel:'Buscar operador por nombre, ID o correo',
  noOperators:'No hay operadores que coincidan en esta clínica.',colOperator:'Operador',
  clinicianUpdated:'Datos del médico actualizados y registrados en auditoría.',
  clinicianBlocked:'Médico bloqueado y registrado en auditoría.',
  clinicianUnblocked:'Médico desbloqueado y registrado en auditoría.',
  clinicianDeleted:'Médico ocultado de la vista (conservado en base de datos y registrado en auditoría).',
  confirmSoftDeleteClinician:'¿Ocultar este médico del sistema? Su información permanecerá guardada en MongoDB y la acción quedará en auditoría.',
  operatorUpdated:'Datos del operador actualizados y registrados en auditoría.',
  operatorBlocked:'Operador bloqueado y registrado en auditoría.',
  operatorUnblocked:'Operador desbloqueado y registrado en auditoría.',
  operatorDeleted:'Operador ocultado de la vista (conservado en base de datos y registrado en auditoría).',
  confirmSoftDeleteOperator:'¿Ocultar este operador del sistema? Su información permanecerá guardada en MongoDB y la acción quedará en auditoría.',
  patientMenu:'Panel paciente',examStatusHeading:'Estado de exámenes',examOrdersHeading:'Órdenes de exámenes',
  requestExamBtn:'Solicitar examen',requestExamTitle:'Solicitar examen a paciente',
  requestExamHint:'Crea una orden de examen para uno de tus pacientes vinculados. Aparecerá en el panel del operador y en el estado de exámenes del paciente.',
  examNameLabel:'Nombre del examen solicitado',examNotesLabel:'Indicaciones (opcional)',requestExamSubmit:'Crear solicitud de examen',
  orderCreated:'Orden de examen creada y registrada en auditoría.',
  patientOrdersHint:'Exámenes solicitados por tu médico. Selecciona uno si te lo realizaste en un centro externo para subir el archivo y revisar su estado.',
  operatorOrdersHint:'Actualiza el estado de las solicitudes creadas por los médicos (Pendiente → Confirmado → Validado) o adjunta el archivo del examen.',
  searchOrdersLabel:'Buscar por examen, paciente o médico',noExamOrders:'No hay órdenes de exámenes registradas todavía.',
  orderStatus_pending:'Pendiente',orderStatus_confirmed:'Confirmado',orderStatus_validated:'Validado',
  requestedBy:'Solicitado por',fileAttached:'Archivo adjunto',noFileAttached:'Sin archivo adjunto aún',
  uploadExternalForOrder:'Subir archivo (centro externo)',replaceOrderFile:'Reemplazar archivo',attachOrderFile:'Adjuntar archivo',
  orderUploadTitle:'Subir archivo a orden de examen',orderUploadSubmit:'Subir archivo',
  orderFileUploaded:'Archivo subido y vinculado a la orden de examen.',
  originCenterOptional:'Centro de origen (vacío = examen interno de esta clínica)',
  btnConfirmOrder:'Confirmar',btnValidateOrder:'Validar',btnValidateNeedsFile:'Validar (sube archivo primero)',
  orderConfirmed:'Orden pasada a estado Confirmado y registrada en auditoría.',
  orderValidated:'Orden pasada a estado Validado y registrada en auditoría.',
  FILE_REQUIRED_TO_VALIDATE:'Debes subir o adjuntar el archivo del examen antes de poder validarlo.',
  viewOrderFileBtn:'Ver documento',viewOrderFileTitle:'Vista previa del documento'
});

Object.assign(copy.en,{
  admin:'Administration',operator:'Operator',enterAdmin:'Enter as administration',enterOperator:'Enter as operator',
  adminEntryHint:'Register patients and assign them to a clinician.',operatorEntryHint:'Upload external exams and record the originating centre.',
  adminDelivery:'Manage patients, clinicians and links of this clinic. Every action is recorded in the audit log.',
  operatorDelivery:'Search patients and upload their external exams with the originating centre.',
  stopgapNote:'Minimal interim interface for the demonstration: functional, not the final design.',
  patientsHeading:'Patients',cliniciansHeading:'Clinicians',linksHeading:'Links',uploadExamsHeading:'Upload exams',
  createPatientTitle:'Register patient',firstName:'First name',lastName:'Last name',documentId:'National ID (optional)',
  contactEmail:'Contact email (optional)',patientIdOptional:'Internal identifier (optional)',
  patientIdHint:'Leave it empty to generate one automatically.',createPatient:'Register patient',
  patientCreated:'Patient registered. You can now assign them to a clinician.',
  searchPatientsTitle:'Search patients',searchPatientsLabel:'First name, last name, ID, email or national ID',searchAction:'Search',
  noPatients:'No matching patients in this clinic.',linkedTo:'Assigned clinician',notLinked:'No clinician assigned',
  chooseClinician:'Choose a clinician',choosePatient:'Choose a patient',assign:'Assign',assigned:'Patient assigned to the clinician.',
  linksTitle:'Patient–clinician links',linksHint:'Only clinicians of this clinic. The clinician sees the patient as soon as the link exists.',
  noLinks:'No links yet.',linkState_active:'Active',
  PATIENT_NOT_FOUND:'The patient does not exist in this clinic or is not available to this profile.',
  CLINICIAN_NOT_FOUND:'The clinician does not exist in this clinic.',
  PATIENT_ALREADY_EXISTS:'A patient with that identifier already exists in this clinic.',
  LINK_ALREADY_EXISTS:'That patient is already assigned to that clinician.',
  ORIGIN_NOT_ALLOWED:'This profile cannot record exams with that origin.',
  CLINICIAN_REQUIRED:'Choose a clinician before assigning.',
  originCenter:'Originating centre',staffFileLimits:'PDF, PNG, JPG or MP4 · up to 4 MB · an X-ray must be PNG or JPG · fictional documents only.',
  uploadExternal:'Upload external exam',uploadExternalHint:'The exam is recorded as external, with the centre that issued it. This profile does not record internal exams.',
  chooseUploadPatient:'Select a patient from “Patients” to upload their exam.',uploadFor:'Upload exam',uploadedFor:'Exam uploaded for',
  CENTER_REQUIRED:'Enter the originating centre of the external exam.',XRAY_IMAGE_REQUIRED:'An X-ray must be a PNG or JPG image.',
  PATIENT_REQUIRED:'Choose the exam patient.',staffUploaded:'Exam uploaded. The patient’s assigned clinician will see it.',
  uploadInternal:'Upload own exam (internal)',uploadInternalHint:'Exam performed at this clinic (for example, your kinesiology assessment) for one of your linked patients.',
  noLinkedPatients:'You have no linked patients yet.',clinicianUploaded:'Internal exam uploaded. It now appears in your file list.',
  accessCodeLabel:'Registered by the clinic? Sign in with your access code',accessCodeEnter:'Sign in with code',
  issueCode:'Access code',accessCodeOnce:'Patient access code. It is shown only once: hand it over now. Issuing another one invalidates it.',
  accessCodeExpires:'Expires',INVALID_ACCESS_CODE:'The code is invalid or has expired. Ask the clinic for a new one.',
  clinicianMenu:'Clinician panel',operatorMenu:'Operator panel',adminMenu:'Admin panel',
  clinicianPatientsTitle:'Linked patients',clinicianPatientsHint:'Search for a patient and select them to review their exams.',
  clinicianPatientPlaceholder:'Type name, last name, ID or national ID...',selectedPatientEyebrow:'Selected patient profile',
  viewPatientExams:'View exams',changePatient:'Switch patient',showAllPatients:'Show all exams',
  patientExamCountOne:'1 exam',patientExamCountMany:'exams',noMatchingClinicianPatients:'No linked patients match that search.',
  searchCliniciansLabel:'Search clinician by name, ID or email',noClinicians:'No matching clinicians in this clinic.',
  colPatient:'Patient',colIdRut:'ID / National ID',colState:'Status',colDetail:'Details',colClinician:'Clinician',colClinic:'Clinic',colPatientsCount:'Patients',
  stateActive:'Active',stateBlocked:'Blocked',btnEdit:'Edit',btnBlock:'Block',btnUnblock:'Unblock',btnDelete:'Delete',
  btnSaveChanges:'Save changes',btnCancel:'Cancel',patientUpdated:'Patient details updated and recorded in audit.',
  patientBlocked:'Patient blocked and recorded in audit.',patientUnblocked:'Patient unblocked and recorded in audit.',
  patientDeleted:'Patient hidden from view (preserved in database and recorded in audit).',
  confirmSoftDelete:'Hide this patient from the interface? Their record will remain in MongoDB and the action will be logged in audit.',
  lblEmail:'Email',lblRut:'National ID',lblCreated:'Created',lblClinic:'Clinic',lblSpecialties:'Specialties',lblValidated:'Validated',
  lblLinkId:'Link ID',lblAssignedPatients:'Assigned patients',noneLabel:'Not specified',yesLabel:'Yes',noLabel:'No',
  loginHeading:'Sign in',loginRoleHint:'Select your role and enter your credentials.',
  phoneLabel:'Phone number',phoneVerifyHint:'We will verify whether your number is invited or registered at the clinic.',
  verifyPhoneBtn:'Verify number',changePhoneBtn:'Change number',emailLabel:'Email address',passwordLabel:'Password',
  createPasswordLabel:'Create your password (min. 4 characters)',activateAndEnter:'Activate account & sign in',
  patientStatusRegistered:'Number verified · registered account. Enter your password to continue.',
  patientStatusInvited:'Code verified · create your password to activate access.',
  enterInvitationHint:'Your number is invited. Enter the 2-hour invitation code provided by the clinic.',
  invitationCodeLabel:'Invitation code',verifyInvitationBtn:'Verify code',
  INVALID_INVITATION_CODE:'The invitation code is invalid or has already been used.',
  INVITATION_CODE_EXPIRED:'The invitation code has expired (valid for 2 hours). Ask the clinic for a new one.',
  PHONE_REQUIRED:'The patient must have a registered phone number to issue an invitation code.',
  issueInvitationBtn:'Invitation code (2h)',invitationCodeGenerated:'Invitation code generated (valid for 2 hours)',
  invitationExpires2h:'Valid for 2 hours · expires',
  staffLoginSubtitle_clinician:'Clinician sign-in with email and password.',
  staffLoginSubtitle_admin:'Administrator sign-in with email and password.',
  staffLoginSubtitle_operator:'Operator sign-in with email and password.',
  contactPhone:'Access phone number (invitation)',lblPhone:'Phone',
  PATIENT_NOT_INVITED:'This phone number is neither invited nor registered at the clinic.',
  ACCOUNT_BLOCKED:'This account is blocked. Please contact administration.',
  PASSWORD_NOT_SET:'You must create your password first to activate this account.',
  PHONE_ALREADY_EXISTS:'A user is already registered with that phone number.',
  profileMenu:'Profile',signOut:'Sign out',lblName:'Name',lblAge:'Age',yearsOld:'years',notRegistered:'Not recorded',
  backToRoles:'← Back to profiles',
  roleLoginTitle_patient:'Patient Sign In',roleLoginTitle_clinician:'Clinician Sign In',
  roleLoginTitle_admin:'Admin Sign In',roleLoginTitle_operator:'Operator Sign In',
  registerPanelTitle:'Registration panel',registerPanelHint:'Register a new patient, clinician or operator. Every registration is stored in MongoDB and audited.',
  birthDateLabel:'Date of birth (optional)',initialPasswordLabel:'Initial password (min. 6)',specialtyLabel:'Specialty (optional)',
  createClinicianBtn:'Register clinician',createOperatorBtn:'Register operator',
  clinicianCreated:'Clinician registered with JWT access and logged in audit.',
  operatorCreated:'Operator registered with JWT access and logged in audit.',
  EMAIL_ALREADY_EXISTS:'An account is already registered with that email address.',
  CLINICIAN_ALREADY_EXISTS:'A clinician with that identifier already exists in this clinic.',
  OPERATOR_NOT_FOUND:'The operator does not exist in this clinic.',
  operatorsHeading:'Operators',searchOperatorsLabel:'Search operator by name, ID or email',
  noOperators:'No matching operators in this clinic.',colOperator:'Operator',
  clinicianUpdated:'Clinician details updated and recorded in audit.',
  clinicianBlocked:'Clinician blocked and recorded in audit.',
  clinicianUnblocked:'Clinician unblocked and recorded in audit.',
  clinicianDeleted:'Clinician hidden from view (preserved in database and recorded in audit).',
  confirmSoftDeleteClinician:'Hide this clinician from the interface? Their record will remain in MongoDB and the action will be logged in audit.',
  operatorUpdated:'Operator details updated and recorded in audit.',
  operatorBlocked:'Operator blocked and recorded in audit.',
  operatorUnblocked:'Operator unblocked and recorded in audit.',
  operatorDeleted:'Operator hidden from view (preserved in database and recorded in audit).',
  confirmSoftDeleteOperator:'Hide this operator from the interface? Their record will remain in MongoDB and the action will be logged in audit.',
  patientMenu:'Patient panel',examStatusHeading:'Exam status',examOrdersHeading:'Exam orders',
  requestExamBtn:'Request exam',requestExamTitle:'Request exam for patient',
  requestExamHint:'Create an exam order for one of your linked patients. It will appear in the operator panel and in the patient exam status view.',
  examNameLabel:'Requested exam name',examNotesLabel:'Notes (optional)',requestExamSubmit:'Create exam order',
  orderCreated:'Exam order created and recorded in audit.',
  patientOrdersHint:'Exams requested by your clinician. Select one if performed at an external centre to upload the file and track its status.',
  operatorOrdersHint:'Update the status of clinician exam orders (Pending → Confirmed → Validated) or attach the exam file.',
  searchOrdersLabel:'Search by exam, patient or clinician',noExamOrders:'No exam orders recorded yet.',
  orderStatus_pending:'Pending',orderStatus_confirmed:'Confirmed',orderStatus_validated:'Validated',
  requestedBy:'Requested by',fileAttached:'Attached file',noFileAttached:'No file attached yet',
  uploadExternalForOrder:'Upload file (external centre)',replaceOrderFile:'Replace file',attachOrderFile:'Attach file',
  orderUploadTitle:'Upload file to exam order',orderUploadSubmit:'Upload file',
  orderFileUploaded:'File uploaded and linked to the exam order.',
  originCenterOptional:'Originating centre (empty = internal clinic exam)',
  btnConfirmOrder:'Confirm',btnValidateOrder:'Validate',btnValidateNeedsFile:'Validate (upload file first)',
  orderConfirmed:'Order moved to Confirmed and logged in audit.',
  orderValidated:'Order moved to Validated and logged in audit.',
  FILE_REQUIRED_TO_VALIDATE:'You must upload or attach the exam file before validating this order.',
  viewOrderFileBtn:'View document',viewOrderFileTitle:'Document preview'
});

let staffPatients=[], staffClinicians=[], staffOperators=[], staffLinks=[], staffQuery='', uploadTarget=null, staffUploadKey='', recentUploads=[];
let examOrders=[], patientTab='exams', operatorOrderQuery='', activeOrderForUpload=null;
// Lo que cada rol puede cargar desde la interfaz (el backend lo vuelve a exigir).
const UPLOAD_ORIGIN={operator:'external',clinician:'internal'};
let clinicianPatients=[], issuedCode=null, issuedInvitation=null;
let clinicianTab='exams', selectedClinicianPatient=null, clinicianPatientQuery='';
let operatorTab='orders';
let adminTab='patients', adminClinicianQuery='', adminOperatorQuery='';
let expandedAdminPatients=new Set(), editingAdminPatientId=null;
let expandedAdminClinicians=new Set(), editingAdminClinicianId=null;
let expandedAdminOperators=new Set(), editingAdminOperatorId=null;
let expandedAdminLinks=new Set();

const isRole=role=>me&&me.role===role;
const clinicianName=id=>{const c=staffClinicians.find(x=>x.clinician_id===id);return c?(c.first_name+' '+c.last_name).trim():id;};
const patientNameById=id=>{const p=staffPatients.find(x=>x.patient_id===id);return p?(p.first_name+' '+p.last_name).trim():id;};
const patientFullName=p=>(p.first_name+' '+p.last_name).trim();
const patientDocId=p=>p.document_id||(p.ids&&(p.ids.document_id||p.ids.national_id||p.ids.rut||Object.values(p.ids)[0]))||'';
const patientEmail=p=>p.contact_email||(p.contact&&p.contact.email)||'';

async function searchPatients(){staffPatients=(await api('/api/v1/patients?query='+encodeURIComponent(staffQuery))).results;}
async function loadStaff(){
  if(!me)return;
  if(isRole('patient')){
    examOrders=(await api('/api/v1/exam-orders')).results;
    return;
  }
  if(isRole('clinician')){
    clinicianPatients=await api('/api/patients');
    examOrders=(await api('/api/v1/exam-orders')).results;
    if(selectedClinicianPatient&&!clinicianPatients.some(p=>p.patient_id===selectedClinicianPatient))selectedClinicianPatient=null;
    return;
  }
  if(!STAFF_ROLES.includes(me.role))return;
  await searchPatients();
  if(uploadTarget&&!staffPatients.some(p=>p.patient_id===uploadTarget.patient_id))uploadTarget=null;
  if(isRole('operator')){
    examOrders=(await api('/api/v1/exam-orders')).results;
  }
  if(isRole('admin')){
    staffClinicians=(await api('/api/v1/clinicians')).results;
    staffOperators=(await api('/api/v1/operators')).results;
    staffLinks=(await api('/api/v1/care-team-links')).results;
  }
}

function sidebarConfigForRole(){
  if(isRole('patient'))return {title:'patientMenu',active:patientTab,onSelect:id=>{patientTab=id;clearNotice();render();},items:[{id:'exams',icon:'📄',label:'exams'},{id:'orders',icon:'📊',label:'examStatusHeading'}]};
  if(isRole('clinician'))return {title:'clinicianMenu',active:clinicianTab,onSelect:id=>{
    if(id==='upload'){openClinicianUploadDialog();return;}
    if(id==='order'){openClinicianOrderDialog();return;}
    clinicianTab=id;clearNotice();render();
  },items:[{id:'exams',icon:'📄',label:'exams'},{id:'patients',icon:'👥',label:'patientsHeading'},{id:'order',icon:'📝',label:'requestExamBtn'},{id:'upload',icon:'📤',label:'upload'}]};
  if(isRole('operator'))return {title:'operatorMenu',active:operatorTab,onSelect:id=>{operatorTab=id;clearNotice();render();},items:[{id:'orders',icon:'📋',label:'examOrdersHeading'},{id:'upload',icon:'📤',label:'uploadExamsHeading'},{id:'patients',icon:'👥',label:'patientsHeading'}]};
  if(isRole('admin'))return {title:'adminMenu',active:adminTab,onSelect:id=>{
    if(id==='register'){openRegisterDialog();return;}
    adminTab=id;clearNotice();render();
  },items:[{id:'patients',icon:'👥',label:'patientsHeading'},{id:'clinicians',icon:'🩺',label:'cliniciansHeading'},{id:'operators',icon:'📋',label:'operatorsHeading'},{id:'links',icon:'🔗',label:'linksHeading'},{id:'register',icon:'➕',label:'registerPanelTitle'}]};
  return null;
}

function renderRoleSidebar(){
  const cfg=sidebarConfigForRole();
  const active=Boolean(cfg);
  $('clinician-sidebar').hidden=!active;
  $('workspace-shell').classList.toggle('with-sidebar',active);
  if(!cfg){$('clinician-patients-panel').hidden=true;$('selected-patient-banner').hidden=true;return;}
  $('sidebar-title').textContent=t(cfg.title);
  const nav=$('sidebar-nav');nav.replaceChildren();
  for(const item of cfg.items){
    const btn=el('button',undefined,'sidebar-link'+(cfg.active===item.id?' active':''));
    btn.type='button';
    if(cfg.active===item.id)btn.setAttribute('aria-current','page');
    const icon=el('span',item.icon,'sidebar-icon');icon.setAttribute('aria-hidden','true');
    btn.append(icon,el('span',t(item.label)));
    btn.onclick=()=>cfg.onSelect(item.id);
    nav.append(btn);
  }
}

function renderSelectedPatientBanner(){
  const banner=$('selected-patient-banner');
  const p=clinicianPatients.find(x=>x.patient_id===selectedClinicianPatient);
  if(!isRole('clinician')||clinicianTab!=='exams'||!p){banner.hidden=true;banner.replaceChildren();return;}
  banner.hidden=false;banner.replaceChildren();
  const info=el('div',undefined,'selected-patient-info');
  info.append(el('div',t('selectedPatientEyebrow'),'eyebrow'));
  info.append(el('h2',patientFullName(p)));
  const pDocs=documents.filter(d=>d.patient_id===p.patient_id);
  const pSeen=new Set(pDocs.map(d=>d.document_id));
  const pExtraOrders=examOrders.filter(o=>o.patient_id===p.patient_id&&(!o.document_id||!pSeen.has(o.document_id)));
  const docCount=pDocs.length+pExtraOrders.length;
  const metaParts=[p.patient_id];
  if(patientDocId(p))metaParts.push(patientDocId(p));
  if(patientEmail(p))metaParts.push(patientEmail(p));
  metaParts.push(docCount===1?t('patientExamCountOne'):docCount+' '+t('patientExamCountMany'));
  info.append(el('p',metaParts.join(' · '),'muted small'));
  const actions=el('div',undefined,'actions');
  const switchBtn=el('button',t('changePatient'));switchBtn.type='button';
  switchBtn.onclick=()=>{clinicianTab='patients';clearNotice();render();};
  const clearBtn=el('button',t('showAllPatients'),'quiet');clearBtn.type='button';
  clearBtn.onclick=()=>{selectedClinicianPatient=null;selected=null;clearNotice();render();};
  actions.append(switchBtn,clearBtn);
  banner.append(info,actions);
}

function renderClinicianPatients(){
  const panel=$('clinician-patients-panel');
  const visible=isRole('clinician')&&clinicianTab==='patients';
  panel.hidden=!visible;
  if(!visible)return;
  $('clinician-patient-search').placeholder=t('clinicianPatientPlaceholder');
  const q=clinicianPatientQuery.toLocaleLowerCase(lang);
  const matches=clinicianPatients.filter(p=>{
    if(!q)return true;
    const hay=[p.first_name,p.last_name,p.patient_id,patientDocId(p),patientEmail(p)].join(' ').toLocaleLowerCase(lang);
    return hay.includes(q);
  });
  $('clinician-patients-count').textContent=String(matches.length);
  const list=$('clinician-patient-list');list.replaceChildren();
  if(!clinicianPatients.length){list.append(el('p',t('noLinkedPatients'),'muted'));return;}
  if(!matches.length){list.append(el('p',t('noMatchingClinicianPatients'),'muted'));return;}
  for(const p of matches){
    const isSelected=selectedClinicianPatient===p.patient_id;
    const card=el('article',undefined,'clinician-patient-card'+(isSelected?' selected':''));
    card.dataset.patientId=p.patient_id;
    const info=el('div',undefined,'clinician-patient-info');
    info.append(el('strong',patientFullName(p)));
    const parts=[p.patient_id];
    if(patientDocId(p))parts.push(patientDocId(p));
    if(patientEmail(p))parts.push(patientEmail(p));
    info.append(el('small',parts.join(' · '),'muted'));
    const pDocs=documents.filter(d=>d.patient_id===p.patient_id);
  const pSeen=new Set(pDocs.map(d=>d.document_id));
  const pExtraOrders=examOrders.filter(o=>o.patient_id===p.patient_id&&(!o.document_id||!pSeen.has(o.document_id)));
  const docCount=pDocs.length+pExtraOrders.length;
    const right=el('div',undefined,'actions');
    right.append(el('span',docCount===1?t('patientExamCountOne'):docCount+' '+t('patientExamCountMany'),'badge'));
    const openBtn=el('button',t('viewPatientExams'),'primary');openBtn.type='button';
    const selectPatient=()=>{
      selectedClinicianPatient=p.patient_id;
      clinicianTab='exams';
      selected=null;
      clearNotice();
      render();
      window.scrollTo({top:0,behavior:'smooth'});
    };
    openBtn.onclick=e=>{e.stopPropagation();selectPatient();};
    card.onclick=selectPatient;
    right.append(openBtn);
    card.append(info,right);
    list.append(card);
  }
}

function renderProfileDropdown(){
  const info=$('profile-dropdown-info');
  if(!info||!me)return;
  info.replaceChildren();
  const fullName=((me.first_name||'')+' '+(me.last_name||'')).trim()||me.email;
  const head=el('div',undefined,'profile-dd-head');
  head.append(el('strong',fullName),el('span',t(me.role),'badge'));
  info.append(head);
  const dl=el('dl',undefined,'profile-dd-list');
  const rows=[
    [t('lblName'),fullName],
    [t('lblAge'),me.age!=null?(me.age+' '+t('yearsOld')):t('notRegistered')],
    [t('lblEmail'),me.email||t('noneLabel')],
    [t('lblPhone'),me.phone||t('notRegistered')]
  ];
  for(const [k,v] of rows){
    const item=el('div',undefined,'profile-dd-row');
    item.append(el('dt',k),el('dd',v));
    dl.append(item);
  }
  info.append(dl);
}

function renderStaff(){
  const heading=document.querySelector('#workspace .page-heading h1');
  renderProfileDropdown();
  renderRoleSidebar();
  if(isRole('clinician')){
    const inPatients=clinicianTab==='patients';
    heading.textContent=t(inPatients?'patientsHeading':'exams');
    $('role-hint').textContent=t(inPatients?'clinicianPatientsHint':'clinicianDelivery');
    $('patient-search').hidden=true;
    if($('patient-orders-panel'))$('patient-orders-panel').hidden=true;
    if($('operator-orders'))$('operator-orders').hidden=true;
    $('admin-create').hidden=$('admin-clinicians').hidden=$('admin-operators').hidden=$('admin-links').hidden=true;
    $('staff-workspace').hidden=true;
    document.querySelector('.documents-panel').hidden=inPatients;
    $('structured-workspace').hidden=inPatients;
    renderSelectedPatientBanner();
    renderClinicianPatients();
    return;
  }
  $('clinician-patients-panel').hidden=true;
  $('selected-patient-banner').hidden=true;
  if($('patient-orders-panel'))$('patient-orders-panel').hidden=true;
  if(isRole('operator')){
    const inUpload=operatorTab==='upload',inOrders=operatorTab==='orders';
    heading.textContent=t(inOrders?'examOrdersHeading':inUpload?'uploadExamsHeading':'patientsHeading');
    $('role-hint').textContent=t(inOrders?'operatorOrdersHint':'operatorDelivery');
    $('staff-workspace').hidden=false;
    $('admin-create').hidden=$('admin-clinicians').hidden=$('admin-operators').hidden=$('admin-links').hidden=true;
    if($('operator-orders'))$('operator-orders').hidden=!inOrders;
    $('staff-upload').hidden=!inUpload;
    $('patient-search').hidden=inUpload||inOrders;
    if(inOrders)renderOperatorOrders();
    else if(inUpload)renderStaffUpload();
    else renderOperatorPatients();
    return;
  }
  if($('operator-orders'))$('operator-orders').hidden=true;
  if(isRole('admin')){
    const headingKey=adminTab==='clinicians'?'cliniciansHeading':adminTab==='operators'?'operatorsHeading':adminTab==='links'?'linksHeading':'patientsHeading';
    heading.textContent=t(headingKey);
    $('role-hint').textContent=t('adminDelivery');
    $('staff-workspace').hidden=false;
    $('staff-upload').hidden=true;
    $('admin-create').hidden=true;
    $('patient-search').hidden=adminTab!=='patients';
    $('admin-clinicians').hidden=adminTab!=='clinicians';
    $('admin-operators').hidden=adminTab!=='operators';
    $('admin-links').hidden=adminTab!=='links';
    if(adminTab==='patients')renderAdminPatientsTable();
    else if(adminTab==='clinicians')renderAdminCliniciansTable();
    else if(adminTab==='operators')renderAdminOperatorsTable();
    else if(adminTab==='links')renderAdminLinksTable();
    return;
  }
  // Paciente
  const inOrders=patientTab==='orders';
  heading.textContent=t(inOrders?'examStatusHeading':'exams');
  if(inOrders)$('role-hint').textContent=t('patientOrdersHint');
  $('staff-workspace').hidden=true;
  if($('patient-orders-panel'))$('patient-orders-panel').hidden=!inOrders;
  document.querySelector('.documents-panel').hidden=inOrders;
  $('structured-workspace').hidden=inOrders;
  if(inOrders)renderPatientOrders();
}

function renderOperatorPatients(){
  const list=$('patient-results');list.replaceChildren();
  if(!staffPatients.length){list.append(el('p',t('noPatients'),'muted'));return;}
  for(const p of staffPatients){
    const isSelected=uploadTarget&&uploadTarget.patient_id===p.patient_id;
    const card=el('article',undefined,'clinician-patient-card'+(isSelected?' selected':''));
    card.dataset.patientId=p.patient_id;
    const info=el('div',undefined,'clinician-patient-info');
    info.append(el('strong',patientFullName(p)));
    const parts=[p.patient_id];
    if(patientDocId(p))parts.push(patientDocId(p));
    if(patientEmail(p))parts.push(patientEmail(p));
    parts.push(p.linked_clinician_ids.length?t('linkedTo')+': '+p.linked_clinician_ids.join(', '):t('notLinked'));
    info.append(el('small',parts.join(' · '),'muted'));
    const right=el('div',undefined,'actions');
    if(p.state==='blocked')right.append(el('span',t('stateBlocked'),'badge state-blocked'));
    const b=el('button',t('uploadFor'),'primary');b.type='button';
    const pickPatient=()=>{
      uploadTarget=p;staffUploadKey='';operatorTab='upload';clearNotice();render();
      setTimeout(()=>{if($('su-center'))$('su-center').focus();},50);
    };
    b.onclick=e=>{e.stopPropagation();pickPatient();};
    card.onclick=pickPatient;
    right.append(b);
    card.append(info,right);
    list.append(card);
  }
}

function detailPairs(entries){
  const dl=el('dl',undefined,'expand-grid');
  for(const [label,val] of entries){
    const box=el('div');box.append(el('dt',label),el('dd',val||t('noneLabel')));dl.append(box);
  }
  return dl;
}

function renderAdminPatientsTable(){
  const list=$('patient-results');list.replaceChildren();
  if(!staffPatients.length){list.append(el('p',t('noPatients'),'muted'));return;}
  const wrap=el('div',undefined,'table-scroll');
  const table=el('table',undefined,'expandable-table');
  const thead=el('thead'),hr=el('tr');
  [t('colPatient'),t('colIdRut'),t('colState'),t('colDetail')].forEach(h=>hr.append(el('th',h)));
  thead.append(hr);table.append(thead);
  const tbody=el('tbody');
  for(const p of staffPatients){
    const open=expandedAdminPatients.has(p.patient_id);
    const blocked=p.state==='blocked';
    const tr=el('tr',undefined,'summary-row'+(open?' expanded':''));
    tr.dataset.patientId=p.patient_id;
    const tdName=el('td');tdName.append(el('strong',patientFullName(p)));
    const tdId=el('td',p.patient_id+(patientDocId(p)?' · '+patientDocId(p):''));
    const tdState=el('td');tdState.append(el('span',t(blocked?'stateBlocked':'stateActive'),'badge '+(blocked?'state-blocked':'state-active')));
    const tdToggle=el('td');
    const toggleBtn=el('button',open?'▼':'▶','quiet toggle-row-btn');
    toggleBtn.type='button';toggleBtn.setAttribute('aria-expanded',String(open));
    const toggle=()=>{
      if(open){expandedAdminPatients.delete(p.patient_id);if(editingAdminPatientId===p.patient_id)editingAdminPatientId=null;}
      else expandedAdminPatients.add(p.patient_id);
      renderAdminPatientsTable();
    };
    toggleBtn.onclick=e=>{e.stopPropagation();toggle();};
    tr.onclick=toggle;
    tdToggle.append(toggleBtn);
    tr.append(tdName,tdId,tdState,tdToggle);
    tbody.append(tr);

    if(open){
      const detailTr=el('tr',undefined,'detail-row');
      const td=el('td');td.colSpan=4;
      const box=el('div',undefined,'expand-panel');
      box.append(detailPairs([
        [t('patient'),patientFullName(p)],
        ['ID',p.patient_id],
        [t('lblRut'),patientDocId(p)],
        [t('lblEmail'),patientEmail(p)],
        [t('lblPhone'),p.contact_phone||(p.contact&&p.contact.phone)||''],
        [t('colState'),t(blocked?'stateBlocked':'stateActive')],
        [t('linkedTo'),p.linked_clinician_ids.length?p.linked_clinician_ids.map(clinicianName).join(', '):t('notLinked')],
        [t('lblCreated'),p.created_at?date(p.created_at):'']
      ]));

      if(editingAdminPatientId===p.patient_id){
        const form=el('form',undefined,'inline-edit-form form-grid');
        const fFirst=el('div'),iFirst=el('input');iFirst.required=true;iFirst.maxLength=80;iFirst.value=p.first_name||'';
        fFirst.append(el('label',t('firstName')),iFirst);
        const fLast=el('div'),iLast=el('input');iLast.required=true;iLast.maxLength=80;iLast.value=p.last_name||'';
        fLast.append(el('label',t('lastName')),iLast);
        const fDoc=el('div'),iDoc=el('input');iDoc.maxLength=30;iDoc.value=patientDocId(p);
        fDoc.append(el('label',t('documentId')),iDoc);
        const fMail=el('div'),iMail=el('input');iMail.type='email';iMail.maxLength=150;iMail.value=patientEmail(p);
        fMail.append(el('label',t('contactEmail')),iMail);
        const fPhone=el('div'),iPhone=el('input');iPhone.type='tel';iPhone.maxLength=30;iPhone.value=p.contact_phone||(p.contact&&p.contact.phone)||'';
        fPhone.append(el('label',t('contactPhone')),iPhone);
        const fActions=el('div',undefined,'actions full-span');
        const saveBtn=el('button',t('btnSaveChanges'),'primary');saveBtn.type='submit';
        const cancelBtn=el('button',t('btnCancel'),'quiet');cancelBtn.type='button';
        cancelBtn.onclick=()=>{editingAdminPatientId=null;renderAdminPatientsTable();};
        fActions.append(saveBtn,cancelBtn);
        form.append(fFirst,fLast,fDoc,fMail,fPhone,fActions);
        form.onsubmit=e=>{e.preventDefault();perform(saveBtn,async()=>{
          const body={first_name:iFirst.value.trim(),last_name:iLast.value.trim(),document_id:iDoc.value.trim()||null,contact_email:iMail.value.trim()||null,contact_phone:iPhone.value.trim()||null};
          await api('/api/v1/patients/'+encodeURIComponent(p.patient_id),{method:'PATCH',body:JSON.stringify(body)});
          editingAdminPatientId=null;await loadStaff();render();notify(t('patientUpdated'));
        });};
        box.append(form);
      }

      const actions=el('div',undefined,'actions admin-patient-actions');
      // 1. Editar
      const editBtn=el('button','✏️ '+t('btnEdit'));editBtn.type='button';
      editBtn.onclick=()=>{editingAdminPatientId=editingAdminPatientId===p.patient_id?null:p.patient_id;renderAdminPatientsTable();};
      // 2. Bloquear / Desbloquear
      const blockBtn=el('button',(blocked?'🔓 '+t('btnUnblock'):'🔒 '+t('btnBlock')),blocked?'':'warn-btn');blockBtn.type='button';
      blockBtn.onclick=()=>perform(blockBtn,async()=>{
        await api('/api/v1/patients/'+encodeURIComponent(p.patient_id)+'/block',{method:'PATCH',body:JSON.stringify({blocked:!blocked})});
        await loadStaff();render();notify(t(blocked?'patientUnblocked':'patientBlocked'));
      });
      // 3. Eliminar (soft-delete)
      const delBtn=el('button','🗑️ '+t('btnDelete'),'danger');delBtn.type='button';
      delBtn.onclick=()=>{
        if(!window.confirm(t('confirmSoftDelete')))return;
        perform(delBtn,async()=>{
          await api('/api/v1/patients/'+encodeURIComponent(p.patient_id),{method:'DELETE'});
          expandedAdminPatients.delete(p.patient_id);
          if(editingAdminPatientId===p.patient_id)editingAdminPatientId=null;
          await loadStaff();render();notify(t('patientDeleted'));
        });
      };
      actions.append(editBtn,blockBtn,delBtn);
      if(!blocked&&(p.contact_phone||(p.contact&&p.contact.phone))){
        actions.append(invitationCodeButton(p));
      }
      box.append(actions);
      if(issuedInvitation&&issuedInvitation.patient_id===p.patient_id)box.append(invitationCodeBox(issuedInvitation));
      td.append(box);detailTr.append(td);tbody.append(detailTr);
    }
  }
  table.append(tbody);wrap.append(table);list.append(wrap);
}

function renderAdminCliniciansTable(){
  const list=$('clinicians-list');list.replaceChildren();
  const q=adminClinicianQuery.toLocaleLowerCase(lang);
  const matches=staffClinicians.filter(c=>{
    if(!q)return true;
    return [c.first_name,c.last_name,c.clinician_id,c.contact_email||'',c.clinic_id||''].join(' ').toLocaleLowerCase(lang).includes(q);
  });
  $('admin-clinicians-count').textContent=String(matches.length);
  if(!matches.length){list.append(el('p',t('noClinicians'),'muted'));return;}
  const wrap=el('div',undefined,'table-scroll');
  const table=el('table',undefined,'expandable-table');
  const thead=el('thead'),hr=el('tr');
  [t('colClinician'),t('colIdRut'),t('colState'),t('colPatientsCount'),t('colDetail')].forEach(h=>hr.append(el('th',h)));
  thead.append(hr);table.append(thead);
  const tbody=el('tbody');
  for(const c of matches){
    const open=expandedAdminClinicians.has(c.clinician_id);
    const blocked=c.state==='blocked';
    const assigned=staffLinks.filter(l=>l.clinician_id===c.clinician_id&&l.state==='active');
    const tr=el('tr',undefined,'summary-row'+(open?' expanded':''));
    const tdName=el('td');tdName.append(el('strong',(c.first_name+' '+c.last_name).trim()));
    const tdId=el('td',c.clinician_id);
    const tdState=el('td');tdState.append(el('span',t(blocked?'stateBlocked':'stateActive'),'badge '+(blocked?'state-blocked':'state-active')));
    const tdCount=el('td');tdCount.append(el('span',String(assigned.length),'badge'));
    const tdToggle=el('td');
    const toggleBtn=el('button',open?'▼':'▶','quiet toggle-row-btn');toggleBtn.type='button';
    const toggle=()=>{
      if(open){expandedAdminClinicians.delete(c.clinician_id);if(editingAdminClinicianId===c.clinician_id)editingAdminClinicianId=null;}
      else expandedAdminClinicians.add(c.clinician_id);
      renderAdminCliniciansTable();
    };
    toggleBtn.onclick=e=>{e.stopPropagation();toggle();};
    tr.onclick=toggle;
    tdToggle.append(toggleBtn);
    tr.append(tdName,tdId,tdState,tdCount,tdToggle);
    tbody.append(tr);

    if(open){
      const detailTr=el('tr',undefined,'detail-row');
      const td=el('td');td.colSpan=5;
      const box=el('div',undefined,'expand-panel');
      box.append(detailPairs([
        [t('colClinician'),(c.first_name+' '+c.last_name).trim()],
        ['ID',c.clinician_id],
        [t('lblEmail'),c.contact_email||''],
        [t('lblClinic'),c.clinic_id||''],
        [t('lblSpecialties'),(c.specialties&&c.specialties.length)?c.specialties.join(', '):''],
        [t('lblValidated'),c.validated?t('yesLabel'):t('noLabel')],
        [t('colState'),t(blocked?'stateBlocked':'stateActive')],
        [t('lblAssignedPatients'),assigned.length?assigned.map(l=>patientNameById(l.patient_id)+' ('+l.patient_id+')').join(', '):t('noneLabel')]
      ]));

      if(editingAdminClinicianId===c.clinician_id){
        const form=el('form',undefined,'inline-edit-form form-grid');
        const fFirst=el('div'),iFirst=el('input');iFirst.required=true;iFirst.maxLength=80;iFirst.value=c.first_name||'';
        fFirst.append(el('label',t('firstName')),iFirst);
        const fLast=el('div'),iLast=el('input');iLast.required=true;iLast.maxLength=80;iLast.value=c.last_name||'';
        fLast.append(el('label',t('lastName')),iLast);
        const fMail=el('div'),iMail=el('input');iMail.type='email';iMail.maxLength=150;iMail.value=c.contact_email||'';
        fMail.append(el('label',t('emailLabel')),iMail);
        const fSpec=el('div'),iSpec=el('input');iSpec.maxLength=80;iSpec.value=(c.specialties&&c.specialties[0])||'';
        fSpec.append(el('label',t('specialtyLabel')),iSpec);
        const fActions=el('div',undefined,'actions full-span');
        const saveBtn=el('button',t('btnSaveChanges'),'primary');saveBtn.type='submit';
        const cancelBtn=el('button',t('btnCancel'),'quiet');cancelBtn.type='button';
        cancelBtn.onclick=()=>{editingAdminClinicianId=null;renderAdminCliniciansTable();};
        fActions.append(saveBtn,cancelBtn);
        form.append(fFirst,fLast,fMail,fSpec,fActions);
        form.onsubmit=e=>{e.preventDefault();perform(saveBtn,async()=>{
          const body={first_name:iFirst.value.trim(),last_name:iLast.value.trim(),contact_email:iMail.value.trim()||null,specialty:iSpec.value.trim()||null};
          await api('/api/v1/clinicians/'+encodeURIComponent(c.clinician_id),{method:'PATCH',body:JSON.stringify(body)});
          editingAdminClinicianId=null;await loadStaff();render();notify(t('clinicianUpdated'));
        });};
        box.append(form);
      }

      const actions=el('div',undefined,'actions admin-patient-actions');
      const editBtn=el('button','✏️ '+t('btnEdit'));editBtn.type='button';
      editBtn.onclick=()=>{editingAdminClinicianId=editingAdminClinicianId===c.clinician_id?null:c.clinician_id;renderAdminCliniciansTable();};
      const blockBtn=el('button',(blocked?'🔓 '+t('btnUnblock'):'🔒 '+t('btnBlock')),blocked?'':'warn-btn');blockBtn.type='button';
      blockBtn.onclick=()=>perform(blockBtn,async()=>{
        await api('/api/v1/clinicians/'+encodeURIComponent(c.clinician_id)+'/block',{method:'PATCH',body:JSON.stringify({blocked:!blocked})});
        await loadStaff();render();notify(t(blocked?'clinicianUnblocked':'clinicianBlocked'));
      });
      const delBtn=el('button','🗑️ '+t('btnDelete'),'danger');delBtn.type='button';
      delBtn.onclick=()=>{
        if(!window.confirm(t('confirmSoftDeleteClinician')))return;
        perform(delBtn,async()=>{
          await api('/api/v1/clinicians/'+encodeURIComponent(c.clinician_id),{method:'DELETE'});
          expandedAdminClinicians.delete(c.clinician_id);
          if(editingAdminClinicianId===c.clinician_id)editingAdminClinicianId=null;
          await loadStaff();render();notify(t('clinicianDeleted'));
        });
      };
      actions.append(editBtn,blockBtn,delBtn);
      box.append(actions);
      td.append(box);detailTr.append(td);tbody.append(detailTr);
    }
  }
  table.append(tbody);wrap.append(table);list.append(wrap);
}

function renderAdminOperatorsTable(){
  const list=$('operators-list');list.replaceChildren();
  const q=adminOperatorQuery.toLocaleLowerCase(lang);
  const matches=staffOperators.filter(o=>{
    if(!q)return true;
    return [o.first_name,o.last_name,o.operator_id,o.email||''].join(' ').toLocaleLowerCase(lang).includes(q);
  });
  $('admin-operators-count').textContent=String(matches.length);
  if(!matches.length){list.append(el('p',t('noOperators'),'muted'));return;}
  const wrap=el('div',undefined,'table-scroll');
  const table=el('table',undefined,'expandable-table');
  const thead=el('thead'),hr=el('tr');
  [t('colOperator'),t('colIdRut'),t('lblEmail'),t('colState'),t('colDetail')].forEach(h=>hr.append(el('th',h)));
  thead.append(hr);table.append(thead);
  const tbody=el('tbody');
  for(const o of matches){
    const open=expandedAdminOperators.has(o.operator_id);
    const blocked=o.state==='blocked';
    const tr=el('tr',undefined,'summary-row'+(open?' expanded':''));
    const tdName=el('td');tdName.append(el('strong',(o.first_name+' '+o.last_name).trim()));
    const tdId=el('td',o.operator_id);
    const tdEmail=el('td',o.email||'—');
    const tdState=el('td');tdState.append(el('span',t(blocked?'stateBlocked':'stateActive'),'badge '+(blocked?'state-blocked':'state-active')));
    const tdToggle=el('td');
    const toggleBtn=el('button',open?'▼':'▶','quiet toggle-row-btn');toggleBtn.type='button';
    const toggle=()=>{
      if(open){expandedAdminOperators.delete(o.operator_id);if(editingAdminOperatorId===o.operator_id)editingAdminOperatorId=null;}
      else expandedAdminOperators.add(o.operator_id);
      renderAdminOperatorsTable();
    };
    toggleBtn.onclick=e=>{e.stopPropagation();toggle();};
    tr.onclick=toggle;
    tdToggle.append(toggleBtn);
    tr.append(tdName,tdId,tdEmail,tdState,tdToggle);
    tbody.append(tr);

    if(open){
      const detailTr=el('tr',undefined,'detail-row');
      const td=el('td');td.colSpan=5;
      const box=el('div',undefined,'expand-panel');
      box.append(detailPairs([
        [t('colOperator'),(o.first_name+' '+o.last_name).trim()],
        ['ID',o.operator_id],
        [t('lblEmail'),o.email||''],
        [t('colState'),t(blocked?'stateBlocked':'stateActive')],
        [t('lblCreated'),o.created_at?date(o.created_at):'']
      ]));

      if(editingAdminOperatorId===o.operator_id){
        const form=el('form',undefined,'inline-edit-form form-grid');
        const fFirst=el('div'),iFirst=el('input');iFirst.required=true;iFirst.maxLength=80;iFirst.value=o.first_name||'';
        fFirst.append(el('label',t('firstName')),iFirst);
        const fLast=el('div'),iLast=el('input');iLast.required=true;iLast.maxLength=80;iLast.value=o.last_name||'';
        fLast.append(el('label',t('lastName')),iLast);
        const fMail=el('div'),iMail=el('input');iMail.type='email';iMail.required=true;iMail.maxLength=150;iMail.value=o.email||'';
        fMail.append(el('label',t('emailLabel')),iMail);
        const fActions=el('div',undefined,'actions full-span');
        const saveBtn=el('button',t('btnSaveChanges'),'primary');saveBtn.type='submit';
        const cancelBtn=el('button',t('btnCancel'),'quiet');cancelBtn.type='button';
        cancelBtn.onclick=()=>{editingAdminOperatorId=null;renderAdminOperatorsTable();};
        fActions.append(saveBtn,cancelBtn);
        form.append(fFirst,fLast,fMail,fActions);
        form.onsubmit=e=>{e.preventDefault();perform(saveBtn,async()=>{
          const body={first_name:iFirst.value.trim(),last_name:iLast.value.trim(),email:iMail.value.trim()};
          await api('/api/v1/operators/'+encodeURIComponent(o.operator_id),{method:'PATCH',body:JSON.stringify(body)});
          editingAdminOperatorId=null;await loadStaff();render();notify(t('operatorUpdated'));
        });};
        box.append(form);
      }

      const actions=el('div',undefined,'actions admin-patient-actions');
      const editBtn=el('button','✏️ '+t('btnEdit'));editBtn.type='button';
      editBtn.onclick=()=>{editingAdminOperatorId=editingAdminOperatorId===o.operator_id?null:o.operator_id;renderAdminOperatorsTable();};
      const blockBtn=el('button',(blocked?'🔓 '+t('btnUnblock'):'🔒 '+t('btnBlock')),blocked?'':'warn-btn');blockBtn.type='button';
      blockBtn.onclick=()=>perform(blockBtn,async()=>{
        await api('/api/v1/operators/'+encodeURIComponent(o.operator_id)+'/block',{method:'PATCH',body:JSON.stringify({blocked:!blocked})});
        await loadStaff();render();notify(t(blocked?'operatorUnblocked':'operatorBlocked'));
      });
      const delBtn=el('button','🗑️ '+t('btnDelete'),'danger');delBtn.type='button';
      delBtn.onclick=()=>{
        if(!window.confirm(t('confirmSoftDeleteOperator')))return;
        perform(delBtn,async()=>{
          await api('/api/v1/operators/'+encodeURIComponent(o.operator_id),{method:'DELETE'});
          expandedAdminOperators.delete(o.operator_id);
          if(editingAdminOperatorId===o.operator_id)editingAdminOperatorId=null;
          await loadStaff();render();notify(t('operatorDeleted'));
        });
      };
      actions.append(editBtn,blockBtn,delBtn);
      box.append(actions);
      td.append(box);detailTr.append(td);tbody.append(detailTr);
    }
  }
  table.append(tbody);wrap.append(table);list.append(wrap);
}

function renderAdminLinksTable(){
  $('admin-links-count').textContent=String(staffLinks.length);
  const pSelect=$('lk-patient'),cSelect=$('lk-clinician');
  const prevP=pSelect.value,prevC=cSelect.value;
  pSelect.replaceChildren();pSelect.append(el('option',t('choosePatient')));pSelect.options[0].value='';
  for(const p of staffPatients.filter(x=>x.state!=='blocked')){
    const o=el('option',patientFullName(p)+' · '+p.patient_id);o.value=p.patient_id;pSelect.append(o);
  }
  if(staffPatients.some(p=>p.patient_id===prevP))pSelect.value=prevP;
  cSelect.replaceChildren();cSelect.append(el('option',t('chooseClinician')));cSelect.options[0].value='';
  for(const c of staffClinicians.filter(x=>x.state!=='blocked')){
    const o=el('option',clinicianName(c.clinician_id)+' · '+c.clinician_id);o.value=c.clinician_id;cSelect.append(o);
  }
  if(staffClinicians.some(c=>c.clinician_id===prevC))cSelect.value=prevC;

  const list=$('links-list');list.replaceChildren();
  if(!staffLinks.length){list.append(el('p',t('noLinks'),'muted'));return;}
  const wrap=el('div',undefined,'table-scroll');
  const table=el('table',undefined,'expandable-table');
  const thead=el('thead'),hr=el('tr');
  [t('colPatient'),t('colClinician'),t('colState'),t('colDetail')].forEach(h=>hr.append(el('th',h)));
  thead.append(hr);table.append(thead);
  const tbody=el('tbody');
  for(const l of staffLinks){
    const open=expandedAdminLinks.has(l.link_id);
    const p=staffPatients.find(x=>x.patient_id===l.patient_id);
    const c=staffClinicians.find(x=>x.clinician_id===l.clinician_id);
    const tr=el('tr',undefined,'summary-row'+(open?' expanded':''));
    const tdP=el('td');tdP.append(el('strong',p?patientFullName(p):l.patient_id),el('small',' '+l.patient_id,'muted'));
    const tdC=el('td');tdC.append(el('strong',clinicianName(l.clinician_id)));
    const tdState=el('td');tdState.append(el('span',t('linkState_'+l.state),'badge state-active'));
    const tdToggle=el('td');
    const toggleBtn=el('button',open?'▼':'▶','quiet toggle-row-btn');toggleBtn.type='button';
    const toggle=()=>{if(open)expandedAdminLinks.delete(l.link_id);else expandedAdminLinks.add(l.link_id);renderAdminLinksTable();};
    toggleBtn.onclick=e=>{e.stopPropagation();toggle();};
    tr.onclick=toggle;
    tdToggle.append(toggleBtn);
    tr.append(tdP,tdC,tdState,tdToggle);
    tbody.append(tr);

    if(open){
      const detailTr=el('tr',undefined,'detail-row');
      const td=el('td');td.colSpan=4;
      const box=el('div',undefined,'expand-panel');
      box.append(detailPairs([
        [t('lblLinkId'),l.link_id],
        [t('colPatient'),(p?patientFullName(p)+' · ':'')+l.patient_id+(p&&patientEmail(p)?' · '+patientEmail(p):'')],
        [t('colClinician'),clinicianName(l.clinician_id)+' · '+l.clinician_id+(c&&c.contact_email?' · '+c.contact_email:'')],
        [t('lblClinic'),l.clinic_id||''],
        [t('colState'),t('linkState_'+l.state)],
        [t('lblCreated'),l.created_at?date(l.created_at):'']
      ]));
      td.append(box);detailTr.append(td);tbody.append(detailTr);
    }
  }
  table.append(tbody);wrap.append(table);list.append(wrap);
}

function renderStaffUpload(){
  const origin=UPLOAD_ORIGIN[me.role];$('staff-upload').hidden=!origin;if(!origin)return;
  $('staff-upload-title').textContent=t(origin==='external'?'uploadExternal':'uploadInternal');
  $('staff-upload-hint').textContent=t(origin==='external'?'uploadExternalHint':'uploadInternalHint');
  $('su-center-field').hidden=origin!=='external';
  $('su-patient-field').hidden=!isRole('clinician');
  $('su-patient-bar').hidden=isRole('clinician');
  const name=$('su-patient-name');
  name.textContent=uploadTarget?t('patient')+': '+patientFullName(uploadTarget)+' · '+uploadTarget.patient_id:t('chooseUploadPatient');
  if(isRole('clinician')){
    const select=$('su-patient'),current=selectedClinicianPatient||select.value;select.replaceChildren();
    if(!clinicianPatients.length){const o=el('option',t('noLinkedPatients'));o.value='';select.append(o);}
    for(const p of clinicianPatients){const o=el('option',p.first_name+' '+p.last_name+' · '+p.patient_id);o.value=p.patient_id;select.append(o);}
    if(clinicianPatients.some(p=>p.patient_id===current))select.value=current;
  }
  const list=$('staff-uploads');list.replaceChildren();
  for(const u of recentUploads){const row=el('article',undefined,'staff-row');row.append(el('strong',u.filename),el('span',t('docType_'+(u.document_type||'clinical_document')),'badge'),el('small',t('uploadedFor')+' '+u.patient_id+(u.origin_center?' · '+u.origin_center:'')+' · '+date(u.created_at)));list.append(row);}
}

function mediaTypeOf(file){return file.type||({pdf:'application/pdf',png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',mp4:'video/mp4'}[file.name.split('.').pop().toLowerCase()]||'application/octet-stream');}

$('su-pick-patient').onclick=()=>{operatorTab='patients';clearNotice();render();};
$('su-file').onchange=()=>{staffUploadKey='';clearNotice();};
$('staff-upload-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const origin=UPLOAD_ORIGIN[me.role],file=$('su-file').files[0],type=$('su-type').value;
  const patientId=isRole('clinician')?$('su-patient').value:uploadTarget&&uploadTarget.patient_id;
  if(!patientId)throw Error('PATIENT_REQUIRED');
  if(!file)throw Error('EMPTY_FILE');if(file.size>4*1024*1024)throw Error('FILE_TOO_LARGE');
  const media=mediaTypeOf(file);if(type==='xray_image'&&!['image/png','image/jpeg'].includes(media))throw Error('XRAY_IMAGE_REQUIRED');
  const headers={'Content-Type':media,'X-File-Name':encodeURIComponent(file.name),'X-Exam-Origin':origin,'X-Document-Type':type,'Idempotency-Key':staffUploadKey=staffUploadKey||crypto.randomUUID()};
  if(origin==='external'){const center=$('su-center').value.trim();if(center.length<2)throw Error('CENTER_REQUIRED');headers['X-Origin-Center']=encodeURIComponent(center);}
  const doc=await api('/api/v1/patients/'+encodeURIComponent(patientId)+'/exam-documents',{method:'POST',headers,body:file});
  staffUploadKey='';$('staff-upload-form').reset();recentUploads=[doc,...recentUploads].slice(0,5);
  if(isRole('clinician'))await refresh();else render();notify(t(isRole('clinician')?'clinicianUploaded':'staffUploaded'));
});};

// --- Modal Subir examen del Profesional (fondo desenfocado) ---
let clinicianUploadKey='';

function populateClinicianUploadPatients(){
  const select=$('cu-patient');if(!select)return;
  const current=selectedClinicianPatient||select.value;
  select.replaceChildren();
  if(!clinicianPatients.length){const o=el('option',t('noLinkedPatients'));o.value='';select.append(o);return;}
  for(const p of clinicianPatients){
    const o=el('option',p.first_name+' '+p.last_name+' · '+p.patient_id);o.value=p.patient_id;select.append(o);
  }
  if(clinicianPatients.some(p=>p.patient_id===current))select.value=current;
}

function openClinicianUploadDialog(){
  populateClinicianUploadPatients();
  clearNotice();
  const dlg=$('clinician-upload-dialog');
  if(dlg&&!dlg.open)dlg.showModal();
}

function closeClinicianUploadDialog(){
  const dlg=$('clinician-upload-dialog');
  if(dlg&&dlg.open)dlg.close();
}

if($('close-clinician-upload-dialog'))$('close-clinician-upload-dialog').onclick=closeClinicianUploadDialog;
if($('clinician-upload-dialog'))$('clinician-upload-dialog').addEventListener('click',e=>{
  if(e.target===$('clinician-upload-dialog'))closeClinicianUploadDialog();
});
if($('cu-file'))$('cu-file').onchange=()=>{clinicianUploadKey='';clearNotice();};
if($('clinician-upload-form'))$('clinician-upload-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const file=$('cu-file').files[0],type=$('cu-type').value,patientId=$('cu-patient').value;
  if(!patientId)throw Error('PATIENT_REQUIRED');
  if(!file)throw Error('EMPTY_FILE');if(file.size>4*1024*1024)throw Error('FILE_TOO_LARGE');
  const media=mediaTypeOf(file);if(type==='xray_image'&&!['image/png','image/jpeg'].includes(media))throw Error('XRAY_IMAGE_REQUIRED');
  const headers={'Content-Type':media,'X-File-Name':encodeURIComponent(file.name),'X-Exam-Origin':'internal','X-Document-Type':type,'Idempotency-Key':clinicianUploadKey=clinicianUploadKey||crypto.randomUUID()};
  await api('/api/v1/patients/'+encodeURIComponent(patientId)+'/exam-documents',{method:'POST',headers,body:file});
  clinicianUploadKey='';$('clinician-upload-form').reset();closeClinicianUploadDialog();
  clinicianTab='exams';await refresh();notify(t('clinicianUploaded'));
});};

// --- Órdenes de exámenes: Médico solicita -> Paciente sube / ve estado -> Operador actualiza estados ---
function orderBadgeClass(status){
  if(status==='validated')return 'badge state-active';
  if(status==='confirmed')return 'badge';
  return 'badge state-blocked';
}

function renderPatientOrders(){
  const list=$('patient-orders-list');if(!list)return;
  list.replaceChildren();
  if($('patient-orders-count'))$('patient-orders-count').textContent=String(examOrders.length);
  if(!examOrders.length){list.append(el('p',t('noExamOrders'),'muted'));return;}
  for(const o of examOrders){
    const card=el('article',undefined,'clinician-patient-card');
    const info=el('div',undefined,'clinician-patient-info');
    info.append(el('strong',o.exam_name));
    const meta=[t('docType_'+(o.document_type||'clinical_document')),t('requestedBy')+': '+o.clinician_name];
    if(o.created_at)meta.push(date(o.created_at));
    info.append(el('small',meta.join(' · '),'muted'));
    if(o.notes)info.append(el('small',o.notes,'muted'));
    const fileTxt=o.filename?(t('fileAttached')+': '+o.filename+(o.origin_center?' · '+o.origin_center:'')):t('noFileAttached');
    info.append(el('small',fileTxt));
    const right=el('div',undefined,'actions');
    right.append(el('span',t('orderStatus_'+o.status),orderBadgeClass(o.status)));
    if(o.document_id){
      const viewBtn=el('button','👁️ '+t('viewOrderFileBtn'));viewBtn.type='button';
      viewBtn.onclick=()=>perform(viewBtn,()=>openOrderPreviewDialog(o));
      right.append(viewBtn);
    }
    if(o.status!=='validated'){
      const upBtn=el('button','📤 '+t(o.filename?'replaceOrderFile':'uploadExternalForOrder'),'primary');
      upBtn.type='button';
      upBtn.onclick=()=>openOrderUploadDialog(o);
      right.append(upBtn);
    }
    card.append(info,right);
    list.append(card);
  }
}

function renderOperatorOrders(){
  const list=$('operator-orders-list');if(!list)return;
  list.replaceChildren();
  const q=operatorOrderQuery.toLocaleLowerCase(lang);
  const matches=examOrders.filter(o=>{
    if(!q)return true;
    return [o.exam_name,o.patient_name,o.patient_id,o.clinician_name,o.status,o.filename||'',o.origin_center||''].join(' ').toLocaleLowerCase(lang).includes(q);
  });
  if($('operator-orders-count'))$('operator-orders-count').textContent=String(matches.length);
  if(!matches.length){list.append(el('p',t('noExamOrders'),'muted'));return;}
  for(const o of matches){
    const card=el('article',undefined,'clinician-patient-card');
    const info=el('div',undefined,'clinician-patient-info');
    info.append(el('strong',o.exam_name+' · '+o.patient_name));
    const meta=[o.patient_id,t('docType_'+(o.document_type||'clinical_document')),t('requestedBy')+': '+o.clinician_name];
    if(o.created_at)meta.push(date(o.created_at));
    info.append(el('small',meta.join(' · '),'muted'));
    if(o.notes)info.append(el('small',o.notes,'muted'));
    const fileTxt=o.filename?(t('fileAttached')+': '+o.filename+(o.origin_center?' · '+o.origin_center:' (interno)')):t('noFileAttached');
    info.append(el('small',fileTxt));
    const right=el('div',undefined,'actions');
    right.append(el('span',t('orderStatus_'+o.status),orderBadgeClass(o.status)));
    if(o.document_id){
      const viewBtn=el('button','👁️ '+t('viewOrderFileBtn'));viewBtn.type='button';
      viewBtn.onclick=()=>perform(viewBtn,()=>openOrderPreviewDialog(o));
      right.append(viewBtn);
    }
    if(o.status!=='validated'){
      const upBtn=el('button','📎 '+t(o.filename?'replaceOrderFile':'attachOrderFile'));
      upBtn.type='button';
      upBtn.onclick=()=>openOrderUploadDialog(o);
      right.append(upBtn);
    }
    if(o.status==='pending'){
      const cBtn=el('button','✓ '+t('btnConfirmOrder'),'primary');cBtn.type='button';
      cBtn.onclick=()=>perform(cBtn,async()=>{
        await api('/api/v1/exam-orders/'+encodeURIComponent(o.order_id)+'/status',{method:'PATCH',body:JSON.stringify({status:'confirmed'})});
        await loadStaff();render();notify(t('orderConfirmed'));
      });
      right.append(cBtn);
    }else if(o.status==='confirmed'){
      const hasFile=Boolean(o.document_id||o.filename);
      const vBtn=el('button',hasFile?('✅ '+t('btnValidateOrder')):('🔒 '+t('btnValidateNeedsFile')),hasFile?'primary':'quiet');
      vBtn.type='button';
      if(!hasFile){
        vBtn.disabled=true;
        vBtn.title=t('FILE_REQUIRED_TO_VALIDATE');
      }else{
        vBtn.onclick=()=>perform(vBtn,async()=>{
          await api('/api/v1/exam-orders/'+encodeURIComponent(o.order_id)+'/status',{method:'PATCH',body:JSON.stringify({status:'validated'})});
          await loadStaff();render();notify(t('orderValidated'));
        });
      }
      right.append(vBtn);
    }
    card.append(info,right);
    list.append(card);
  }
}

function openClinicianOrderDialog(){
  const select=$('co-patient');if(!select)return;
  const current=selectedClinicianPatient||select.value;
  select.replaceChildren();
  if(!clinicianPatients.length){const o=el('option',t('noLinkedPatients'));o.value='';select.append(o);}
  for(const p of clinicianPatients){const o=el('option',p.first_name+' '+p.last_name+' · '+p.patient_id);o.value=p.patient_id;select.append(o);}
  if(clinicianPatients.some(p=>p.patient_id===current))select.value=current;
  clearNotice();
  const dlg=$('clinician-order-dialog');
  if(dlg&&!dlg.open)dlg.showModal();
}
function closeClinicianOrderDialog(){const dlg=$('clinician-order-dialog');if(dlg&&dlg.open)dlg.close();}
if($('close-clinician-order-dialog'))$('close-clinician-order-dialog').onclick=closeClinicianOrderDialog;
if($('clinician-order-dialog'))$('clinician-order-dialog').addEventListener('click',e=>{if(e.target===$('clinician-order-dialog'))closeClinicianOrderDialog();});
if($('clinician-order-form'))$('clinician-order-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const patient_id=$('co-patient').value,exam_name=$('co-name').value.trim(),document_type=$('co-type').value,notes=$('co-notes').value.trim();
  if(!patient_id)throw Error('PATIENT_REQUIRED');
  await api('/api/v1/exam-orders',{method:'POST',body:JSON.stringify({patient_id,exam_name,document_type,notes})});
  $('clinician-order-form').reset();closeClinicianOrderDialog();
  await loadStaff();render();notify(t('orderCreated'));
});};

function openOrderUploadDialog(order){
  activeOrderForUpload=order;
  $('order-upload-form').reset();
  $('ou-order-summary').textContent=order.exam_name+' · '+order.patient_name+' ('+t('orderStatus_'+order.status)+')';
  const isPat=isRole('patient');
  $('ou-center').required=isPat;
  $('ou-center-label').textContent=t(isPat?'originCenter':'originCenterOptional');
  clearNotice();
  const dlg=$('order-upload-dialog');
  if(dlg&&!dlg.open)dlg.showModal();
}
function closeOrderUploadDialog(){activeOrderForUpload=null;const dlg=$('order-upload-dialog');if(dlg&&dlg.open)dlg.close();}
if($('close-order-upload-dialog'))$('close-order-upload-dialog').onclick=closeOrderUploadDialog;
if($('order-upload-dialog'))$('order-upload-dialog').addEventListener('click',e=>{if(e.target===$('order-upload-dialog'))closeOrderUploadDialog();});
if($('order-upload-form'))$('order-upload-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  if(!activeOrderForUpload)return;
  const file=$('ou-file').files[0];
  if(!file)throw Error('EMPTY_FILE');if(file.size>4*1024*1024)throw Error('FILE_TOO_LARGE');
  const media=mediaTypeOf(file);
  if(activeOrderForUpload.document_type==='xray_image'&&!['image/png','image/jpeg'].includes(media))throw Error('XRAY_IMAGE_REQUIRED');
  const center=$('ou-center').value.trim();
  if(isRole('patient')&&center.length<2)throw Error('CENTER_REQUIRED');
  const headers={'Content-Type':media,'X-File-Name':encodeURIComponent(file.name)};
  if(center.length>=2){headers['X-Origin-Center']=encodeURIComponent(center);headers['X-Exam-Origin']='external';}
  else headers['X-Exam-Origin']='internal';
  await api('/api/v1/exam-orders/'+encodeURIComponent(activeOrderForUpload.order_id)+'/upload',{method:'POST',headers,body:file});
  $('order-upload-form').reset();closeOrderUploadDialog();
  await refresh();notify(t('orderFileUploaded'));
});};
if($('operator-order-search'))$('operator-order-search').oninput=e=>{operatorOrderQuery=e.target.value.trim();renderOperatorOrders();};

let orderPreviewURL='';
function clearOrderPreview(){
  if(orderPreviewURL){URL.revokeObjectURL(orderPreviewURL);orderPreviewURL='';}
  if($('op-preview-body'))$('op-preview-body').replaceChildren();
}
function closeOrderPreviewDialog(){
  clearOrderPreview();
  const dlg=$('order-preview-dialog');
  if(dlg&&dlg.open)dlg.close();
}
if($('close-order-preview-dialog'))$('close-order-preview-dialog').onclick=closeOrderPreviewDialog;
if($('order-preview-dialog')){
  $('order-preview-dialog').addEventListener('click',e=>{if(e.target===$('order-preview-dialog'))closeOrderPreviewDialog();});
  $('order-preview-dialog').addEventListener('close',clearOrderPreview);
}
async function openOrderPreviewDialog(order){
  const res=await fetch('/api/v1/exam-orders/'+encodeURIComponent(order.order_id)+'/file',{headers:{Authorization:'Bearer '+token}});
  if(!res.ok){if(res.status===401)signout();throw Error('genericError');}
  const ctype=(res.headers.get('content-type')||'').split(';')[0].trim();
  const blob=await res.blob();
  clearOrderPreview();
  orderPreviewURL=URL.createObjectURL(blob);
  const metaParts=[order.exam_name,order.patient_name,order.filename||''];
  if(order.origin_center)metaParts.push(order.origin_center);
  $('op-preview-meta').textContent=metaParts.filter(Boolean).join(' · ');
  const body=$('op-preview-body');body.replaceChildren();
  if(ctype==='application/pdf'){
    const viewer=el('div',undefined,'pdf-viewer');
    body.append(viewer);
    renderPDF(blob,viewer);
  }else if(ctype.startsWith('image/')){
    const img=el('img');img.src=orderPreviewURL;img.alt=order.filename||'Documento';img.style.maxWidth='100%';img.style.borderRadius='10px';
    body.append(img);
  }else if(ctype.startsWith('video/')){
    const vid=el('video');vid.src=orderPreviewURL;vid.controls=true;vid.style.maxWidth='100%';vid.style.borderRadius='10px';
    body.append(vid);
  }
  const dlWrap=el('div',undefined,'actions');dlWrap.style.marginTop='12px';
  const dl=el('a','⬇️ '+t('download'),'badge');dl.href=orderPreviewURL;dl.download=order.filename||'examen';
  dlWrap.append(dl);
  body.append(dlWrap);
  const dlg=$('order-preview-dialog');
  if(dlg&&!dlg.open)dlg.showModal();
}

function invitationCodeButton(p){
  const b=el('button','📨 '+t('issueInvitationBtn'));b.type='button';
  b.onclick=()=>perform(b,async()=>{
    issuedInvitation=await api('/api/v1/patients/'+encodeURIComponent(p.patient_id)+'/invitation-code',{method:'POST'});
    render();
  });
  return b;
}
function invitationCodeBox(inv){
  const box=el('div',undefined,'note');box.style.flexBasis='100%';
  box.append(
    el('p',t('invitationCodeGenerated')+' · '+(inv.patient_name||inv.patient_id)+' ('+(inv.phone||'')+')'),
    el('div',inv.invitation_code||inv.code,'secret'),
    el('small',t('invitationExpires2h')+': '+date(inv.expires_at))
  );
  return box;
}
function codeButton(p){
  const b=el('button','🔑 '+t('issueCode'));b.type='button';
  b.onclick=()=>perform(b,async()=>{issuedCode=await api('/api/v1/patients/'+encodeURIComponent(p.patient_id)+'/access-code',{method:'POST'});render();});
  return b;
}
function codeBox(){
  const box=el('div',undefined,'note');box.style.flexBasis='100%';
  box.append(el('p',t('accessCodeOnce')),el('div',issuedCode.access_code,'secret'),el('small',t('accessCodeExpires')+': '+date(issuedCode.expires_at)));
  return box;
}

$('patient-search-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{issuedCode=null;issuedInvitation=null;staffQuery=$('ps-query').value.trim();await searchPatients();render();});};
$('admin-clinician-search').oninput=e=>{adminClinicianQuery=e.target.value.trim();renderAdminCliniciansTable();};
if($('admin-operator-search'))$('admin-operator-search').oninput=e=>{adminOperatorQuery=e.target.value.trim();renderAdminOperatorsTable();};
$('clinician-patient-search').oninput=e=>{clinicianPatientQuery=e.target.value.trim();renderClinicianPatients();};

$('link-create-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const pid=$('lk-patient').value,cid=$('lk-clinician').value;
  if(!pid)throw Error('PATIENT_REQUIRED');
  if(!cid)throw Error('CLINICIAN_REQUIRED');
  await api('/api/v1/care-team-links',{method:'POST',body:JSON.stringify({patient_id:pid,clinician_id:cid})});
  await loadStaff();render();notify(t('assigned'));
});};

// --- Modal Panel de registro del Administrador (Paciente, Médico, Operador) ---
let registerKind='patient';

function syncRegisterModal(){
  document.querySelectorAll('[data-register-kind]').forEach(btn=>{
    const act=btn.dataset.registerKind===registerKind;
    btn.classList.toggle('active',act);
    btn.setAttribute('aria-selected',String(act));
  });
  $('patient-form').hidden=registerKind!=='patient';
  $('clinician-register-form').hidden=registerKind!=='clinician';
  $('operator-register-form').hidden=registerKind!=='operator';
  if($('register-invitation-result')){$('register-invitation-result').hidden=true;$('register-invitation-result').replaceChildren();}
}

function openRegisterDialog(kind){
  if(kind)registerKind=kind;
  syncRegisterModal();
  const dlg=$('admin-register-dialog');
  if(dlg&&!dlg.open)dlg.showModal();
}

function closeRegisterDialog(){
  const dlg=$('admin-register-dialog');
  if(dlg&&dlg.open)dlg.close();
}

document.querySelectorAll('[data-register-kind]').forEach(btn=>{
  btn.onclick=()=>{registerKind=btn.dataset.registerKind;clearNotice();syncRegisterModal();};
});
if($('close-register-dialog'))$('close-register-dialog').onclick=closeRegisterDialog;
if($('admin-register-dialog'))$('admin-register-dialog').addEventListener('click',e=>{
  if(e.target===$('admin-register-dialog'))closeRegisterDialog();
});

$('patient-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const body={patient_id:$('np-id').value.trim()||'pac_'+crypto.randomUUID().replace(/-/g,'').slice(0,10),first_name:$('np-first').value.trim(),last_name:$('np-last').value.trim()};
  if($('np-document').value.trim())body.document_id=$('np-document').value.trim();
  if($('np-birth')&&$('np-birth').value)body.birth_date=$('np-birth').value;
  if($('np-contact').value.trim())body.contact_email=$('np-contact').value.trim();
  if($('np-phone').value.trim())body.contact_phone=$('np-phone').value.trim();
  const created=await api('/api/v1/patients',{method:'POST',body:JSON.stringify(body)});
  $('patient-form').reset();staffQuery='';$('ps-query').value='';
  adminTab='patients';await loadStaff();render();
  if(created.invitation_code&&$('register-invitation-result')){
    const resBox=$('register-invitation-result');
    resBox.replaceChildren(
      el('p',t('invitationCodeGenerated')+' · '+(created.first_name+' '+created.last_name).trim()+' ('+(created.contact_phone||'')+')'),
      el('div',created.invitation_code,'secret'),
      el('small',t('invitationExpires2h')+': '+date(created.invitation_expires_at))
    );
    resBox.hidden=false;
  }else{
    closeRegisterDialog();
  }
  notify(t('patientCreated')+' ('+created.patient_id+')');
  if(typeof afterPatientCreated==='function')afterPatientCreated(created);
});};

$('clinician-register-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const body={clinician_id:$('nc-id').value.trim()||'clin_'+crypto.randomUUID().replace(/-/g,'').slice(0,10),first_name:$('nc-first').value.trim(),last_name:$('nc-last').value.trim(),email:$('nc-email').value.trim(),password:$('nc-password').value};
  if($('nc-specialty').value.trim())body.specialty=$('nc-specialty').value.trim();
  const created=await api('/api/v1/clinicians',{method:'POST',body:JSON.stringify(body)});
  $('clinician-register-form').reset();closeRegisterDialog();
  adminTab='clinicians';await loadStaff();render();
  notify(t('clinicianCreated')+' ('+created.clinician_id+')');
});};

$('operator-register-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const body={operator_id:$('no-id').value.trim()||'op_'+crypto.randomUUID().replace(/-/g,'').slice(0,10),first_name:$('no-first').value.trim(),last_name:$('no-last').value.trim(),email:$('no-email').value.trim(),password:$('no-password').value};
  const created=await api('/api/v1/operators',{method:'POST',body:JSON.stringify(body)});
  $('operator-register-form').reset();closeRegisterDialog();
  adminTab='operators';await loadStaff();render();
  notify(t('operatorCreated')+' ('+created.operator_id+')');
});};

// --- Login por rol con colección logins y JWT (vista separada por perfil) ---
let activeLoginRole=null, verifiedPatientPhone='', verifiedPatientStatus='', verifiedInvitationCode='';
const ROLE_ICONS={patient:'👤',clinician:'🩺',admin:'⚙️',operator:'📋'};

function syncLoginUI(){
  const hasRole=Boolean(activeLoginRole);
  if($('role-picker-view'))$('role-picker-view').hidden=hasRole;
  if($('role-login-view'))$('role-login-view').hidden=!hasRole;
  if(!hasRole)return;
  $('role-login-icon').textContent=ROLE_ICONS[activeLoginRole]||'👤';
  $('role-login-title').textContent=t('roleLoginTitle_'+activeLoginRole);
  const isPatient=activeLoginRole==='patient';
  $('patient-login-box').hidden=!isPatient;
  $('staff-login-form').hidden=isPatient;
  if(isPatient){
    const hasVerified=Boolean(verifiedPatientPhone);
    const needsInvitation=hasVerified&&verifiedPatientStatus==='invited'&&!verifiedInvitationCode;
    const showPassword=hasVerified&&!needsInvitation;
    $('patient-phone-form').hidden=hasVerified;
    if($('patient-invitation-form'))$('patient-invitation-form').hidden=!needsInvitation;
    $('patient-password-form').hidden=!showPassword;
    if(needsInvitation&&$('inv-phone-badge'))$('inv-phone-badge').textContent='📱 '+verifiedPatientPhone;
    if(showPassword){
      $('verified-phone-badge').textContent='📱 '+verifiedPatientPhone;
      const invited=verifiedPatientStatus==='invited';
      $('patient-status-hint').textContent=t(invited?'patientStatusInvited':'patientStatusRegistered');
      $('patient-password-label').textContent=t(invited?'createPasswordLabel':'passwordLabel');
      $('patient-login-submit').textContent=t(invited?'activateAndEnter':'enter');
    }
  }else{
    $('staff-login-subtitle').textContent=t('staffLoginSubtitle_'+activeLoginRole);
    $('staff-email').placeholder='ejemplo@gmail.com';
    $('staff-login-submit').textContent=t('enter');
  }
}

function resetPatientLoginForms(){
  verifiedPatientPhone='';verifiedPatientStatus='';verifiedInvitationCode='';
  $('patient-phone-form').reset();
  if($('patient-invitation-form'))$('patient-invitation-form').reset();
  $('patient-password-form').reset();
}

document.querySelectorAll('[data-login-role]').forEach(btn=>{
  btn.onclick=()=>{
    activeLoginRole=btn.dataset.loginRole;
    resetPatientLoginForms();$('staff-login-form').reset();
    clearNotice();syncLoginUI();
    setTimeout(()=>{if(activeLoginRole==='patient')$('patient-phone').focus();else $('staff-email').focus();},30);
  };
});

if($('back-to-roles-btn'))$('back-to-roles-btn').onclick=()=>{
  activeLoginRole=null;resetPatientLoginForms();$('staff-login-form').reset();
  clearNotice();syncLoginUI();
};

const handleChangePhone=()=>{resetPatientLoginForms();clearNotice();syncLoginUI();$('patient-phone').focus();};
$('change-phone-btn').onclick=handleChangePhone;
if($('inv-change-phone-btn'))$('inv-change-phone-btn').onclick=handleChangePhone;

$('patient-phone-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const phone=$('patient-phone').value.trim();
  const res=await api('/api/auth/patient/check-phone',{method:'POST',body:JSON.stringify({phone})});
  verifiedPatientPhone=res.phone||phone;
  verifiedPatientStatus=res.status;
  verifiedInvitationCode='';
  if($('patient-invitation-form'))$('patient-invitation-form').reset();
  $('patient-password-form').reset();
  syncLoginUI();
  if(verifiedPatientStatus==='invited'&&$('patient-invitation-code'))$('patient-invitation-code').focus();
  else $('patient-password').focus();
});};

if($('patient-invitation-form'))$('patient-invitation-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const code=$('patient-invitation-code').value.trim();
  const res=await api('/api/auth/patient/verify-invitation',{method:'POST',body:JSON.stringify({phone:verifiedPatientPhone,code})});
  verifiedInvitationCode=res.code||code;
  $('patient-password-form').reset();
  syncLoginUI();
  $('patient-password').focus();
});};

$('patient-password-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const password=$('patient-password').value;
  const isInvited=verifiedPatientStatus==='invited';
  const result=await api('/api/auth/patient/login',{method:'POST',body:JSON.stringify({
    phone:verifiedPatientPhone,password,activate:isInvited,
    invitation_code:isInvited?verifiedInvitationCode:null
  })});
  resetPatientLoginForms();
  token=result.access_token;me=await api('/api/me');await refresh();syncProfileView();
});};

$('staff-login-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const email=$('staff-email').value.trim(),password=$('staff-password').value;
  const result=await api('/api/auth/staff/login',{method:'POST',body:JSON.stringify({
    role:activeLoginRole,email,password
  })});
  $('staff-login-form').reset();
  token=result.access_token;me=await api('/api/me');await refresh();syncProfileView();
});};

if($('code-form'))$('code-form').onsubmit=e=>{e.preventDefault();perform(e.submitter,async()=>{
  const result=await api('/api/session/access-code',{method:'POST',body:JSON.stringify({access_code:$('access-code').value.trim()})});
  $('code-form').reset();token=result.access_token;me=await api('/api/me');await refresh();syncProfileView();
});};

// Al salir no quedan datos de pacientes del perfil anterior en pantalla.
$('logout').addEventListener('click',()=>{
  clinicianPatients=[];issuedCode=null;issuedInvitation=null;clinicianTab='exams';selectedClinicianPatient=null;clinicianPatientQuery='';
  operatorTab='orders';patientTab='exams';adminTab='patients';adminClinicianQuery='';adminOperatorQuery='';operatorOrderQuery='';
  examOrders=[];activeOrderForUpload=null;
  closeClinicianOrderDialog();closeOrderUploadDialog();
  if($('clinician-order-form'))$('clinician-order-form').reset();
  if($('order-upload-form'))$('order-upload-form').reset();
  if($('operator-order-search'))$('operator-order-search').value='';
  if($('patient-orders-list'))$('patient-orders-list').replaceChildren();
  if($('operator-orders-list'))$('operator-orders-list').replaceChildren();
  activeLoginRole=null;resetPatientLoginForms();
  expandedAdminPatients.clear();editingAdminPatientId=null;expandedAdminClinicians.clear();editingAdminClinicianId=null;expandedAdminOperators.clear();editingAdminOperatorId=null;expandedAdminLinks.clear();
  $('clinician-patient-search').value='';$('admin-clinician-search').value='';if($('admin-operator-search'))$('admin-operator-search').value='';
  $('clinician-patient-list').replaceChildren();$('selected-patient-banner').replaceChildren();
  $('selected-patient-banner').hidden=true;$('clinician-patients-panel').hidden=true;
  $('clinician-sidebar').hidden=true;$('workspace-shell').classList.remove('with-sidebar');
  $('patient-phone-form').reset();$('patient-password-form').reset();$('staff-login-form').reset();
  if($('code-form'))$('code-form').reset();staffPatients=[];staffClinicians=[];staffOperators=[];staffLinks=[];staffQuery='';uploadTarget=null;staffUploadKey='';clinicianUploadKey='';recentUploads=[];
  $('staff-upload-form').reset();if($('clinician-upload-form'))$('clinician-upload-form').reset();closeClinicianUploadDialog();closeRegisterDialog();$('staff-uploads').replaceChildren();$('ps-query').value='';$('patient-form').reset();
  $('patient-results').replaceChildren();$('clinicians-list').replaceChildren();if($('operators-list'))$('operators-list').replaceChildren();$('links-list').replaceChildren();
  syncLoginUI();
});
// Los 4 botones enter-* abren su vista de login dedicada vía [data-login-role].

if($('profile-menu-btn')){
  $('profile-menu-btn').onclick=e=>{
    e.stopPropagation();
    const dd=$('profile-dropdown'),nextHidden=!dd.hidden;
    dd.hidden=nextHidden;
    $('profile-menu-btn').setAttribute('aria-expanded',String(!nextHidden));
  };
  document.addEventListener('click',e=>{
    const wrap=$('profile-menu-wrap'),dd=$('profile-dropdown');
    if(wrap&&dd&&!dd.hidden&&!wrap.contains(e.target)){
      dd.hidden=true;$('profile-menu-btn').setAttribute('aria-expanded','false');
    }
  });
  document.addEventListener('keydown',e=>{
    const dd=$('profile-dropdown');
    if(e.key==='Escape'&&dd&&!dd.hidden){
      dd.hidden=true;$('profile-menu-btn').setAttribute('aria-expanded','false');
    }
  });
}

const origTranslate=translate;
translate=function(){origTranslate();syncLoginUI();};
translate();
