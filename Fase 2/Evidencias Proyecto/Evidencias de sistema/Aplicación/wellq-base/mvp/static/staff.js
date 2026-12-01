// Interfaz mínima (stopgap) para la demo del 12-12: admin, operador y carga del profesional.
// JS plano, mismo patrón que app.js: textos solo por copy/t() (es/en), colores por variables CSS.
Object.assign(copy.es,{admin:'Administración',operator:'Operador',enterAdmin:'Entrar como administración',enterOperator:'Entrar como operador',adminEntryHint:'Registra pacientes y asígnalos a un profesional.',operatorEntryHint:'Carga exámenes externos indicando el centro de origen.',adminDelivery:'Registra pacientes, búscalos y asígnalos a un profesional de esta clínica.',operatorDelivery:'Busca al paciente y carga su examen externo indicando el centro de origen.',stopgapNote:'Interfaz mínima provisoria para la demostración: funcional, no es el diseño final.'});
Object.assign(copy.en,{admin:'Administration',operator:'Operator',enterAdmin:'Enter as administration',enterOperator:'Enter as operator',adminEntryHint:'Register patients and assign them to a clinician.',operatorEntryHint:'Upload external exams and record the originating centre.',adminDelivery:'Register patients, search them and assign them to a clinician of this clinic.',operatorDelivery:'Find the patient and upload their external exam with the originating centre.',stopgapNote:'Minimal interim interface for the demonstration: functional, not the final design.'});

$('enter-admin').onclick=e=>enterDemo('admin',e.currentTarget);
$('enter-operator').onclick=e=>enterDemo('operator',e.currentTarget);

function renderStaff(){}

translate();
