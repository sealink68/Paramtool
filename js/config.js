/* config.js – ALL fixed texts and labels (NL + FR) and settings.
   Change wording here; no other file contains user-facing text. */
"use strict";
var OE = window.OE = window.OE || {};
OE.CFG = {
  APP: "Paramtool",
  SUBDIR: "projecten",          // under General\Upload inside the TechTip library
  SHARE_NAMES: ["TechTip - Documenten", "TechTip - Documents"], // NL/FR or EN local library name
  UPLOAD: ["General", "Upload"], // folders between the library root and projecten\param
  PARAM_DIR: "param",           // one flat folder for ESC and ESA
  URL: "https://sealink68.github.io/Paramtool/",
  TECHTIP_WEB: "https://dorma.sharepoint.com/sites/TechTip/Shared Documents/General/Upload/projecten/param",
  /* Naar TechTip mail. Change the address here if a shared mailbox replaces it. */
  TECHTIP_UPLOAD: { to: "joachim.lust@dormakaba.com", subject: "PARAM-UPLOAD" },
  KEEP: 3,                      // parameter files kept per extension (case-insensitive) per dossier folder
  META: "_esc_info.json",
  PARAM_EXT: [".xml", ".prd", ".dat", ".kmc", ".eep", ".mot"], // union of every device type; per device see FILE_GROUPS[].ext
  PARAM_DENY: [".mhx"], // never a parameter file, for any device
  OTHER: "__other__",
  /* Proline systems. The field app also shows ESA_EXTRA (Tané). param_light calls OE.catalog(), which stays these six. */
  ESA: ["ES250 Proline Easy", "ES250/130 Proline", "ES250/180 Proline", "ES250/FST Proline", "ES400 Proline", "ES500 Proline"],
  /* Field app only. serial/order/file override the Proline rules (no serial, no order, .xml required). */
  ESA_EXTRA: {
    "Tané TH400 Hermetic": { img: "Tane_TH400.webp", serial: true, order: false, file: false }
  },
  /* docs: one pick of Public Documents; program folders (Pavis3\\projects, …) are discovered. eeps and downloads are optional. */
  SOURCES: [
    { key: "docs", label: "Public Documents", hint: "C:\\Users\\Public\\Documents", startIn: "documents" },
    { key: "eeps", label: "EEPS", hint: "C:\\EEPS Files", startIn: "desktop" },
    { key: "downloads", label: "", hint: "", startIn: "downloads" } // picker opens in Downloads; the user must choose the OSI-param subfolder
  ],
  /* One row per device group. First match wins. Add a family or a submodel prefix here.
     id: Chrome picker id, passed as "file-<id>" so each group remembers its own folder.
     ext: parameter extensions for this device (case-insensitive). "Laatste parameterfile",
          the manual picker and save all use it. .mhx is never allowed.
     line: "ESA" or "ESC".
     families: catalog name or the typed "Ander…" name. prefixes: start of the family or submodel.
     Leave both off to match the whole line (put that group last).
     source / fallback: where "Ander bestand kiezen" starts.
     scan: folders "Laatste parameterfile" reads. Omit to search every granted source.
     "downloads" = OSI-param, "eeps" = EEPS Files, "program" = programs[] (Pavis3, Pavis96NG, …),
     "last" = last source folder a file was taken from on this line, "param" = projecten\\param. */
  FILE_GROUPS: [
    { id: "tane", line: "ESA", families: ["Tané TH400 Hermetic"], ext: [] },
    { id: "proline", line: "ESA", ext: [".xml"], source: "downloads", fallback: "param" },
    { id: "eeps", line: "ESC", ext: [".kmc", ".eep"],
      families: ["Kerberos"], prefixes: ["TPB"],
      source: "eeps", programs: ["Pavis3", "Pavis96NG"], fallback: ["program", "last", "param"],
      scan: ["eeps", "program"] },
    { id: "pavis", line: "ESC", ext: [".prd", ".xml", ".dat", ".mot"],
      families: ["Kentaur", "Charon", "Argus", "Geryon", "Orthos"],
      prefixes: ["ETS", "PIL", "FTS", "FGE", "HTS", "HSD", "HSB", "SRD", "STS", "Argus"],
      source: "program", programs: ["Pavis3", "Pavis96NG"], fallback: ["last", "param"] },
    { id: "esc", line: "ESC", ext: [".prd", ".xml", ".dat", ".mot"], source: "last", fallback: "param" }
  ]
};
OE.catalog = function () {
  if (OE.S && OE.S.line === "ESA") {
    var o = {};
    OE.CFG.ESA.forEach(function (n) { o[n] = [{ id: n, img: "proline.webp" }]; });
    return o;
  }
  return OE.MODELS || {};
};
/* Field app: Proline catalog plus ESA_EXTRA. param_light keeps OE.catalog() (the six Proline names). */
OE.fieldCatalog = function () {
  var cat = OE.catalog();
  if (OE.S && OE.S.line === "ESA") {
    var extra = OE.CFG.ESA_EXTRA || {};
    Object.keys(extra).forEach(function (n) {
      cat[n] = [{ id: n, img: extra[n].img }];
    });
  }
  return cat;
};
/* Per product. Proline: no serial, no order, parameter file required. Tané: serial required, no order, no file. ESC: all three. */
OE.productRules = function (form) {
  var esa = OE.S && OE.S.line === "ESA";
  var fam = "";
  if (form) fam = form.fam === OE.CFG.OTHER ? String(form.famOther || "").trim() : (form.fam || "");
  if (!esa) return { serial: true, order: true, file: true };
  var extra = (OE.CFG.ESA_EXTRA || {})[fam];
  if (extra) return { serial: extra.serial !== false, order: !!extra.order, file: !!extra.file };
  return { serial: false, order: false, file: true };
};

OE.T = {
  nl: {
    title: "Paramtool", langNl: "Nederlands", langFr: "Français",
    other: "Ander…", otherPh: "Vrije tekst",
    techH: "Wie ben je?", techP: "Je naam komt in de PDF als technieker. Wordt enkel op deze laptop bewaard.",
    first: "Voornaam", last: "Achternaam", firstPh: "bv. Jan", lastPh: "bv. Peeters", needName: "Vul voor- en achternaam in.",
    techStart: "Verder", techSave: "Opslaan", back: "Terug",
    wizFirst: "Voornaam", wizLast: "Naam", wizRole: "Ben je een ESA- of ESC-technieker?",
    wizAlready: "Al gedaan, verder / Déjà fait, continuer",
    wizLang: "Taal", wizNext: "Verder", wizDone: "Klaar", wizSkip: "Overslaan",
    wizShare: "Kies de bibliotheek {s}.", wizShareOk: "{s} is gekozen. De map General\\Upload\\projecten\\param wordt aangemaakt.",
    wizDocs: "Bronmap op deze pc", wizDocsP: "Kies één keer C:\\Users\\Public\\Documents. Pavis en andere programmappen worden zelf gevonden. Optioneel: Downloads\\OSI-param (niet de map Downloads zelf) en C:\\EEPS Files.",
    folderBlocked: "Chrome weigert deze map omdat ze systeembestanden bevat. Kies een gewone submap, bijvoorbeeld Downloads\\OSI-param, niet de map Downloads zelf.",
    wizRedo: "Setup opnieuw", wizStep: "Stap {n} van {t}",
    lineLabel: "Reeks", lineEsc: "ESC", lineEsa: "ESA",
    folderH: "Map kiezen", folderP: "Kies één keer de bibliotheek ‘{s}’ (of ‘TechTip - Documents’). Synchroniseer eerst de map General of de bibliotheek TechTip. De app maakt General\\Upload\\projecten\\param. ESC en ESA delen deze map; de keuze bovenaan bepaalt alleen of serie- en ordernummer verplicht zijn.",
    shareNow: "Doelmap: {s}\\General\\Upload\\projecten\\param",
    folderPick: "📁 {s} kiezen", folderChange: "📁 {s} wijzigen", folderOther: "Ook {s} kiezen",
    hintDocs: "Kies links Openbare documenten (C:\\Users\\Public\\Documents).",
    hintShare: "Kies de bibliotheek ‘TechTip - Documenten’. De app maakt zelf General\\Upload\\projecten\\param. Kies niet de map param (doe je dat toch, dan werkt het ook).",
    hintEeps: "Kies C:\\EEPS Files. De kiezer opent op het bureaublad.",
    shareBad: "De gekozen map heet ‘{got}’. Kies ‘TechTip - Documenten’ of ‘TechTip - Documents’.",
    docsBad: "In deze map staan geen Pavis-mappen (zoals Pavis3\\projects). Kies links Openbare documenten (C:\\Users\\Public\\Documents).",
    eepsBad: "De gekozen map heet ‘{got}’, niet ‘EEPS Files’. Kies opnieuw C:\\EEPS Files.",
    osiBad: "De gekozen map heet ‘{got}’, niet ‘OSI-param’. Kies de submap Downloads\\OSI-param.",
    folderRenew: "Toestaan",
    folderRenewP: "De browser vraagt opnieuw toestemming. Eén keer ‘Toestaan’ geldt voor alle bewaarde mappen.",
    folderNow: "Gekozen map", folderUse: "projecten-map", folderOk: "Verder naar formulier",
    folderDenied: "Geen toegang tot de map gekregen. Probeer opnieuw.",
    folderErr: "De map kon niet geopend worden: {e}",
    unsupH: "Browser niet ondersteund",
    unsupP: "Deze app heeft toegang nodig tot een map op je laptop (File System Access API). Deze browser kan dat niet. Open https://sealink68.github.io/Paramtool/ in Google Chrome.",
    brwH: "Open Paramtool in Google Chrome",
    brwEdge: "Je gebruikt Microsoft Edge. Op bedrijfslaptops wist Edge bij het afsluiten alle instellingen van de app (taal, naam en gekozen map). In Chrome blijven ze bewaard.",
    brwNoFs: "Deze browser (bv. Firefox) kan geen bestanden in een map op je laptop opslaan. Opslaan is hier niet mogelijk; gebruik Google Chrome.",
    brwSteps: "1. Klik op ‘Link kopiëren’.\n2. Open Google Chrome en plak de link in de adresbalk (Ctrl+V, Enter).\n3. Klik in de adresbalk op het installatie-icoon om Paramtool als app te installeren en gebruik daarna het icoon op het bureaublad of in het startmenu.",
    brwCopy: "📋 Link kopiëren", brwCopied: "✓ Link gekopieerd", brwCopyFail: "Kopiëren lukte niet – selecteer de link en kopieer manueel.", brwGo: "Toch doorgaan",
    formH: "Toestelgegevens", whoTech: "Technieker", whoChange: "Wijzigen", family: "Toestelfamilie", sub: "Submodel", system: "Systeem", choose: "— kies —",
    dossier: "Dossiernummer (ServiceMax)", dossierPh: "bv. 00123456", serial: "Serienummer", order: "Ordernummer",
    dossierFolder: "Mapnaam", file: "Parameterbestand", fileDrop: "Sleep het bestand hierheen of klik om te kiezen",
    fileNone: "Geen bestand gekozen", dateNow: "Datum en tijd (automatisch)",
    exampleImg: "Voorbeeldafbeelding familie", noImg: "Geen afbeelding beschikbaar",
    save: "💾 Opslaan", saving: "Bezig met opslaan…",
    latest: "⬇ Laatste parameterfile ophalen", latestBusy: "Zoeken in de bronmappen…",
    latestNone: "Geen parameterbestand ({e}) gevonden in de bronmappen voor dit toestel. .mhx wordt overgeslagen. Kies het bestand manueel of sta een bronmap toe.",
    badExt: "Dit toestel gebruikt alleen {e}.",
    latestNoSrc: "Kies één keer C:\\Users\\Public\\Documents (de programmappen worden zelf gevonden), of kies het bestand manueel.",
    srcFound: "Gevonden programmappen", srcNone: "Nog geen map met ‘projects’ of ‘Projects’ gevonden.",
    latestOne: "Nieuwste parameterbestand:", latestMany: "Meerdere bestanden gevonden – kies er één:",
    latestUse: "Dit bestand gebruiken", latestOther: "Ander bestand kiezen…", latestErr: "De bronmap kon niet gelezen worden: {e}",
    latestNoDir: "Kies eerst de map {s}.",
    srcH: "Bronmappen", srcAllow: "Toestaan", srcOk: "toegestaan", srcAdd: "+ Map toevoegen", srcRemove: "Verwijderen",
    srcDown: "Downloads\\OSI-param", srcDownHint: "Kies de submap Downloads\\OSI-param (start in Downloads). Niet de map Downloads zelf: Chrome weigert die. Maak die submap zelf als ze er nog niet is. Voor bestanden van http://192.168.10.4.",
    srcAddPh: "bv. Flap Control Center",
    iosPick: "Bestand kiezen",
    iosHint: "Kies het bestand in Bestanden → Downloads. Ruim Downloads daarna zelf op. Zet het daarna in TechTip, map General\\Upload\\projecten\\param. De adapter-wifi (http://192.168.10.4) heeft geen internet: het uploadt pas als je weer online bent.",
    iosShare: "Delen…", iosDown: "Download parameterbestand", iosPdf: "Download PDF",
    resParam: "Opgeslagen in {p}",
    need: "Vul alle verplichte velden in: {f}.", needFile: "parameterbestand",
    existH: "Bestaand dossier gevonden", existP: "Voor {f} / {d} bestaan al gegevens (laatst bijgewerkt {t}).",
    existLoad: "Gegevens laden", loaded: "Gegevens geladen.",
    delConfirm: "Per bestandstype (extensie) worden max. 3 parameterbestanden bewaard. Het oudste bestand van dit type wordt verwijderd:\n{n}\n\nDoorgaan?",
    resH: "Opgeslagen", resFolder: "Map", resFile: "Parameterbestand", resPdf: "PDF", resMeta: "Gegevensbestand",
    resDel: "Verwijderd (oudste van dit bestandstype, max. 3)", resList: "Parameterbestanden in de map (per bestandstype)", noExt: "zonder extensie", active: "actief bij laatste bezoek",
    resOver: "Bestaand bestand met dezelfde naam werd overschreven.",
    copyTip: "Kopieer het Windows-pad", copied: "Gekopieerd ✓",
    winHint: "Stel je Windows-pad in of draai het TechTip-setupscript",
    techData: "Tech-gegevens", techNone: "Geen TechTip-setup", techClear: "Wissen",
    techName: "Naam", techMail: "E-mail", techPc: "PC", techPath: "Pad", techKind: "Type", techDate: "Setupdatum",
    setWin: "Windows-pad", setWinPh: "C:\\Users\\<naam>\\dormakaba Group\\TechTip - Documenten",
    setWinHint: "Alleen je gebruikersnaam mag ook, bv. jan. Leeg = %USERPROFILE%. De map heet op elke pc TechTip - Documenten.",
    newDev: "➕ Nieuw toestel", openPdf: "📄 Open PDF", saveErr: "Opslaan mislukt: {e}",
    toTechTip: "Naar TechTip",
    techTipHint: "Adres gekopieerd. Kies Outlook en plak {to} in Aan als dat leeg is. Het onderwerp moet {s} bevatten. Verstuur daarna.",
    techTipFallback: "De bestanden zijn gedownload. Hang ze aan de mail in Outlook. Aan: {to}. Het onderwerp moet {s} bevatten.",
    techTipNone: "Geen bestanden om naar TechTip te sturen.",
    settings: "⚙ Instellingen", setH: "Instellingen", setName: "Naam technieker", setFolder: "Map", setLang: "Taal",
    srchH: "Bestaand dossier zoeken", srchClose: "Zoeken sluiten", srchPh: "Zoek op dossier, familie, model, serie- of ordernummer…",
    srchLoading: "Laden…", srchNone: "Nog geen dossiers in de map.", srchNoHit: "Geen dossier gevonden.", srchRefresh: "↻ Vernieuwen",
    srchErr: "De map kon niet gelezen worden.", srchCount: "{n} dossiers", newDos: "Nieuw dossier", exFiles: "Bestaande parameterbestanden",
    selected: "Geselecteerd dossier", updatedAt: "bijgewerkt",
    numInfo: "Waar vind ik het serienummer en ordernummer?",
    capPlate: "Nieuw typeplaatje: rood = serienummer (S/N), blauw = ordernummer",
    capProto: "Ouder Kaba-protocol: rood = serienummer (Fabrik-Nr.), blauw = ordernummer (Auftrags-Nr.)",
    enlarge: "Klik om te vergroten",
    offline: "Offline", offlineTip: "Opslaan werkt; TechTip synchroniseert later",
    updAvail: "Nieuwe versie beschikbaar", updBtn: "Vernieuwen", offReady: "Klaar voor offline gebruik",
    updDirty: "Het formulier bevat nog niet opgeslagen gegevens. Nu vernieuwen? Die gegevens gaan dan verloren.",
    edit: "Wijzigen", close: "Sluiten", yes: "Ja", no: "Nee", ok: "OK", cancel: "Annuleren", none: "—"
  },
  fr: {
    title: "Paramtool", langNl: "Nederlands", langFr: "Français",
    other: "Autre…", otherPh: "Texte libre",
    techH: "Qui êtes-vous ?", techP: "Votre nom figure dans le PDF comme technicien. Il est conservé uniquement sur cet ordinateur.",
    first: "Prénom", last: "Nom", firstPh: "p. ex. Jean", lastPh: "p. ex. Dupont", needName: "Indiquez le prénom et le nom.",
    techStart: "Continuer", techSave: "Enregistrer", back: "Retour",
    wizFirst: "Prénom", wizLast: "Nom", wizRole: "Êtes-vous technicien ESA ou ESC ?",
    wizLang: "Langue", wizNext: "Continuer", wizDone: "Terminé", wizSkip: "Passer",
    wizShare: "Choisissez la bibliothèque {s}.", wizShareOk: "{s} est choisi. Le dossier General\\Upload\\projecten\\param est créé.",
    wizDocs: "Dossier source sur ce PC", wizDocsP: "Choisissez une fois C:\\Users\\Public\\Documents. Pavis et les autres programmes sont trouvés automatiquement. Facultatif : Téléchargements\\OSI-param (pas le dossier Téléchargements lui-même) et C:\\EEPS Files.",
    folderBlocked: "Chrome refuse ce dossier parce qu'il contient des fichiers système. Choisissez un sous-dossier ordinaire, par exemple Téléchargements\\OSI-param, pas le dossier Téléchargements lui-même.",
    wizRedo: "Reconfigurer", wizStep: "Étape {n} sur {t}",
    lineLabel: "Gamme", lineEsc: "ESC", lineEsa: "ESA",
    folderH: "Choisir le dossier", folderP: "Choisissez une seule fois la bibliothèque « {s} » (ou « TechTip - Documents »). Synchronisez d'abord le dossier General ou la bibliothèque TechTip. L'app crée General\\Upload\\projecten\\param. ESC et ESA partagent ce dossier ; le choix en haut décide seulement si le numéro de série et de commande sont obligatoires.",
    shareNow: "Dossier cible : {s}\\General\\Upload\\projecten\\param",
    folderPick: "📁 Choisir {s}", folderChange: "📁 Changer {s}", folderOther: "Choisir aussi {s}",
    hintDocs: "Choisissez à gauche Documents publics (C:\\Users\\Public\\Documents).",
    hintShare: "Choisissez la bibliothèque « TechTip - Documenten ». L'app crée elle-même General\\Upload\\projecten\\param. Ne choisissez pas le dossier param (si vous le faites quand même, cela fonctionne aussi).",
    hintEeps: "Choisissez C:\\EEPS Files. Le sélecteur s'ouvre sur le bureau.",
    shareBad: "Le dossier choisi s'appelle « {got} ». Choisissez « TechTip - Documenten » ou « TechTip - Documents ».",
    docsBad: "Ce dossier ne contient pas de dossiers Pavis (comme Pavis3\\projects). Choisissez à gauche Documents publics (C:\\Users\\Public\\Documents).",
    eepsBad: "Le dossier choisi s'appelle « {got} », pas « EEPS Files ». Choisissez à nouveau C:\\EEPS Files.",
    osiBad: "Le dossier choisi s'appelle « {got} », pas « OSI-param ». Choisissez le sous-dossier Téléchargements\\OSI-param.",
    folderRenew: "Autoriser",
    folderRenewP: "Le navigateur redemande l'autorisation. Un seul « Autoriser » vaut pour tous les dossiers enregistrés.",
    folderNow: "Dossier choisi", folderUse: "dossier projecten", folderOk: "Continuer vers le formulaire",
    folderDenied: "L'accès au dossier n'a pas été accordé. Réessayez.",
    folderErr: "Impossible d'ouvrir le dossier : {e}",
    unsupH: "Navigateur non pris en charge",
    unsupP: "Cette application doit accéder à un dossier de votre ordinateur (File System Access API). Ce navigateur ne le permet pas. Ouvrez https://sealink68.github.io/Paramtool/ dans Google Chrome.",
    brwH: "Ouvrez Paramtool dans Google Chrome",
    brwEdge: "Vous utilisez Microsoft Edge. Sur les ordinateurs de l'entreprise, Edge efface à la fermeture tous les réglages de l'app (langue, nom et dossier choisi). Dans Chrome, ils sont conservés.",
    brwNoFs: "Ce navigateur (p. ex. Firefox) ne peut pas enregistrer de fichiers dans un dossier de votre ordinateur. L'enregistrement est impossible ici ; utilisez Google Chrome.",
    brwSteps: "1. Cliquez sur « Copier le lien ».\n2. Ouvrez Google Chrome et collez le lien dans la barre d'adresse (Ctrl+V, Entrée).\n3. Cliquez sur l'icône d'installation dans la barre d'adresse pour installer Paramtool comme app, puis utilisez l'icône sur le bureau ou dans le menu Démarrer.",
    brwCopy: "📋 Copier le lien", brwCopied: "✓ Lien copié", brwCopyFail: "La copie a échoué – sélectionnez le lien et copiez-le manuellement.", brwGo: "Continuer quand même",
    formH: "Données de l'appareil", whoTech: "Technicien", whoChange: "Modifier", family: "Famille d'appareil", sub: "Sous-modèle", system: "Système", choose: "— choisir —",
    dossier: "Numéro de dossier (ServiceMax)", dossierPh: "p. ex. 00123456", serial: "Numéro de série", order: "Numéro de commande",
    dossierFolder: "Nom du dossier", file: "Fichier de paramètres", fileDrop: "Glissez le fichier ici ou cliquez pour choisir",
    fileNone: "Aucun fichier choisi", dateNow: "Date et heure (automatique)",
    exampleImg: "Image d'exemple de la famille", noImg: "Pas d'image disponible",
    save: "💾 Enregistrer", saving: "Enregistrement…",
    latest: "⬇ Récupérer le dernier fichier de paramètres", latestBusy: "Recherche dans les dossiers source…",
    latestNone: "Aucun fichier de paramètres ({e}) trouvé dans les dossiers source de cet appareil. .mhx est ignoré. Choisissez le fichier manuellement ou autorisez un dossier source.",
    badExt: "Cet appareil n'utilise que {e}.",
    latestNoSrc: "Choisissez une fois C:\\Users\\Public\\Documents (les dossiers des programmes sont trouvés automatiquement), ou choisissez le fichier manuellement.",
    srcFound: "Dossiers de programmes trouvés", srcNone: "Aucun dossier « projects » ou « Projects » trouvé pour l'instant.",
    latestOne: "Fichier de paramètres le plus récent :", latestMany: "Plusieurs fichiers trouvés – choisissez-en un :",
    latestUse: "Utiliser ce fichier", latestOther: "Choisir un autre fichier…", latestErr: "Impossible de lire le dossier source : {e}",
    latestNoDir: "Choisissez d'abord le dossier {s}.",
    srcH: "Dossiers source", srcAllow: "Autoriser", srcOk: "autorisé", srcAdd: "+ Ajouter un dossier", srcRemove: "Retirer",
    srcDown: "Téléchargements\\OSI-param", srcDownHint: "Choisissez le sous-dossier Téléchargements\\OSI-param (le sélecteur s'ouvre dans Téléchargements). Pas le dossier Téléchargements lui-même : Chrome le refuse. Créez ce sous-dossier vous-même s'il n'existe pas encore. Pour les fichiers de http://192.168.10.4.",
    srcAddPh: "p. ex. Flap Control Center",
    iosPick: "Choisir un fichier",
    iosHint: "Choisissez le fichier dans Fichiers → Téléchargements. Videz ensuite Téléchargements vous-même. Placez-le ensuite dans TechTip, dossier General\\Upload\\projecten\\param. Le Wi-Fi de l'adaptateur (http://192.168.10.4) n'a pas Internet : l'envoi se fait quand vous êtes de nouveau en ligne.",
    iosShare: "Partager…", iosDown: "Télécharger le fichier de paramètres", iosPdf: "Télécharger le PDF",
    resParam: "Enregistré dans {p}",
    need: "Complétez tous les champs obligatoires : {f}.", needFile: "fichier de paramètres",
    existH: "Dossier existant trouvé", existP: "Des données existent déjà pour {f} / {d} (dernière mise à jour {t}).",
    existLoad: "Charger les données", loaded: "Données chargées.",
    delConfirm: "Au maximum 3 fichiers de paramètres sont conservés par type de fichier (extension). Le plus ancien fichier de ce type sera supprimé :\n{n}\n\nContinuer ?",
    resH: "Enregistré", resFolder: "Dossier", resFile: "Fichier de paramètres", resPdf: "PDF", resMeta: "Fichier de données",
    resDel: "Supprimé (le plus ancien de ce type, max. 3)", resList: "Fichiers de paramètres dans le dossier (par type de fichier)", noExt: "sans extension", active: "actif lors de la dernière visite",
    resOver: "Un fichier existant portant le même nom a été remplacé.",
    copyTip: "Copier le chemin Windows", copied: "Copié ✓",
    winHint: "Indiquez votre chemin Windows ou lancez le script de configuration TechTip",
    techData: "Données technicien", techNone: "Pas de configuration TechTip", techClear: "Effacer",
    techName: "Nom", techMail: "E-mail", techPc: "PC", techPath: "Chemin", techKind: "Type", techDate: "Date de configuration",
    setWin: "Chemin Windows", setWinPh: "C:\\Users\\<nom>\\dormakaba Group\\TechTip - Documenten",
    setWinHint: "Le nom d'utilisateur seul suffit, p. ex. jan. Vide = %USERPROFILE%. Le dossier s'appelle TechTip - Documenten sur chaque PC.",
    newDev: "➕ Nouvel appareil", openPdf: "📄 Ouvrir le PDF", saveErr: "Échec de l'enregistrement : {e}",
    toTechTip: "Vers TechTip",
    techTipHint: "Adresse copiée. Choisissez Outlook et collez {to} dans À si c'est vide. L'objet doit contenir {s}. Envoyez ensuite.",
    techTipFallback: "Les fichiers sont téléchargés. Joignez-les au message dans Outlook. À : {to}. L'objet doit contenir {s}.",
    techTipNone: "Aucun fichier à envoyer vers TechTip.",
    settings: "⚙ Paramètres", setH: "Paramètres", setName: "Nom du technicien", setFolder: "Dossier", setLang: "Langue",
    srchH: "Rechercher un dossier existant", srchClose: "Fermer la recherche", srchPh: "Rechercher par dossier, famille, modèle, n° de série ou de commande…",
    srchLoading: "Chargement…", srchNone: "Aucun dossier dans le dossier pour l'instant.", srchNoHit: "Aucun dossier trouvé.", srchRefresh: "↻ Actualiser",
    srchErr: "Impossible de lire le dossier.", srchCount: "{n} dossiers", newDos: "Nouveau dossier", exFiles: "Fichiers de paramètres existants",
    selected: "Dossier sélectionné", updatedAt: "mis à jour",
    numInfo: "Où trouver le numéro de série et le numéro de commande ?",
    capPlate: "Nouvelle plaque signalétique : rouge = numéro de série (S/N), bleu = numéro de commande",
    capProto: "Ancien protocole Kaba : rouge = numéro de série (Fabrik-Nr.), bleu = numéro de commande (Auftrags-Nr.)",
    enlarge: "Cliquer pour agrandir",
    offline: "Hors ligne", offlineTip: "L'enregistrement fonctionne ; TechTip synchronisera plus tard",
    updAvail: "Nouvelle version disponible", updBtn: "Actualiser", offReady: "Prêt pour une utilisation hors ligne",
    updDirty: "Le formulaire contient des données non enregistrées. Actualiser maintenant ? Ces données seront perdues.",
    edit: "Modifier", close: "Fermer", yes: "Oui", no: "Non", ok: "OK", cancel: "Annuler", none: "—"
  }
};

/* Bilingual PDF labels (always NL / FR). */
OE.PDFT = {
  title: "Paramtool – Toestelgegevens / Données de l'appareil",
  family: "Toestelfamilie / Famille d'appareil",
  sub: "Toestelmodel / Modèle",
  dossier: "Dossiernummer / Numéro de dossier",
  serial: "Serienummer / Numéro de série",
  order: "Ordernummer / Numéro de commande",
  tech: "Technieker / Technicien",
  updated: "Laatste update / Dernière mise à jour",
  files: "Parameterbestanden / Fichiers de paramètres (max. 3 per extensie / par extension)",
  noExt: "zonder extensie / sans extension",
  type: "Bestandstype / Type de fichier",
  active: "ACTIEF bij laatste bezoek / ACTIF lors de la dernière visite",
  date: "Datum / Date",
  example: "Voorbeeldafbeelding familie / Image d'exemple de la famille",
  footer: "Gegenereerd met Paramtool / Généré avec Paramtool"
};

/* Per-screen help ("?" button). "• " lines become a bullet list, "1. " lines a numbered list, "## " lines a sub-heading. */
OE.HELP = {
  nl: {
    title: "Help", close: "Sluiten",
    lang: ["Kies de taal van de app. Je kan later altijd wisselen met NL / FR bovenaan."],
    setup: ["De eerste keer doorloop je de setup: voornaam, naam, ESA of ESC, taal, daarna de mappen.",
      "• ESC-technieker: kies de bibliotheek TechTip (TechTip - Documenten of TechTip - Documents) en C:\\Users\\Public\\Documents. Downloads\\OSI-param en C:\\EEPS Files zijn optioneel. Kies niet de map Downloads zelf.",
      "• ESA-technieker: dezelfde bibliotheek TechTip. Geen bronmap op de pc. ESA en ESC delen General\\Upload\\projecten\\param.",
      "• iPhone/iPad: alleen naam, rol en taal.",
      "• ‘Setup opnieuw’ in Instellingen of in deze help start de wizard opnieuw. Het TechTip-setupscript (v1.4) doet de pc-setup: OneDrive/TechTip-synchronisatie, de map param blijft op dit apparaat, en Chrome-snelkoppelingen van de dormakaba-apps met ?setup=. Synchroniseer eerst de map General of de bibliotheek TechTip."],
    tech: ["Vul je voor- en achternaam in.", "• Je naam verschijnt als technieker in de PDF.", "• Wordt enkel in deze browser bewaard; wijzigen kan via ⚙ Instellingen."],
    folder: ["De app schrijft in de gesynchroniseerde SharePoint-bibliotheek TechTip. De lokale map heet ‘TechTip - Documenten’ of ‘TechTip - Documents’.",
      "• ESA en ESC gebruiken dezelfde map. Proline (ESA): geen serie- of ordernummer, parameterbestand .xml verplicht. Tané TH400 Hermetic (ESA): geen parameterbestand, serienummer verplicht, geen ordernummer. ESC: serie- en ordernummer verplicht.",
      "• Kies de bibliotheek zelf, niet ‘projecten’. De app maakt General\\Upload\\projecten\\param aan als die nog niet bestaat. Alle bestanden komen vlak in param, zonder submap per dossier. Synchroniseer eerst de map General of de bibliotheek TechTip.",
      "• Na een herstart vraagt de browser opnieuw toestemming. Eén knop ‘Toestaan’ geeft alle bewaarde mappen (shares én bronmappen) opnieuw toegang.",
      "• Chrome/Edge weigert sommige systeemmappen (bv. C:\\, Windows, Program Files of de hele gebruikersmap): kies de map TechTip - Documenten of TechTip - Documents zelf.",
      "• Gebruik Google Chrome. Edge wist op bedrijfslaptops de instellingen bij het afsluiten; Firefox kan niet in een map opslaan."],
    form: ["Vul de gegevens van het toestel in en kies het parameterbestand.",
      "• Nieuw dossier: vul gewoon het dossiernummer in.",
      "• Bestaand dossier openen: klik op 🔍 ‘Bestaand dossier zoeken’ en typ dossiernummer, familie, model, serie- of ordernummer. Kies een lijn met de muis of met ↑ ↓ en Enter: alle velden worden ingevuld en je ziet de bestaande parameterbestanden. Kies dan enkel het nieuwe parameterbestand en klik Opslaan.",
      "• Nogmaals op 🔍 klikken of op ✕ (of Esc) sluit het zoeken. ‘Nieuw dossier’ maakt het formulier leeg. ‘↻ Vernieuwen’ leest de map opnieuw in (bv. na wijzigingen door collega’s via TechTip).",
      "• Familie en submodel bepalen de bestandsnaam, niet een submap. Staat het model er niet bij? Kies ‘Ander…’.",
      "• Dossiernummer, familie en submodel (ook ‘Ander…’) zitten in de bestandsnaam. Spaties, stuurtekens en \\ / : * ? \" < > | worden ‘_’. Een punt of spatie op het einde valt weg. In het formulier blijft wat je typte. Serie- en ordernummer zitten niet in de bestandsnaam.",
      "• Serienummer en ordernummer (enkel ESC): op het typeplaatje staat het serienummer na ‘S/N:’ en het ordernummer naast de datum. Op een ouder groen Kaba-protocol (Werkstattabnahmeprotokoll) is het serienummer de ‘Fabrik-Nr.’ en het ordernummer de ‘Auftrags-Nr.’. Zie het ⓘ-icoon naast de velden. Bij ESA (Proline) zijn die velden verborgen en niet verplicht; ze komen niet in de bestandsnaam, de PDF of het infobestand. Tané TH400 Hermetic (ESA): geen parameterbestand en geen ordernummer; het serienummer (‘Serienummer’) is verplicht en komt in de PDF en het infobestand, niet in de bestandsnaam.",
      "• Bestaat het dossier al, dan kan je de gegevens laden.",
      "• Per dossier worden max. 3 parameterbestanden per bestandstype bewaard (bv. 3 × .xml en 3 × .cfg; .xml en .XML zijn hetzelfde type, bestanden zonder extensie vormen een eigen groep). Bij een 4e bestand van hetzelfde type wordt het oudste van dat type verwijderd (je krijgt eerst een melding). Het nieuwste van elk type is ‘actief bij laatste bezoek’.",
      "• Bovenaan: ESA of ESC. ESA toont de zes Proline-systemen (ES250 Proline Easy, ES250/130 Proline, ES250/180 Proline, ES250/FST Proline, ES400 Proline en ES500 Proline) plus Tané TH400 Hermetic. Proline: geen serie- of ordernummer, parameterbestand .xml verplicht. Tané: geen parameterbestand, serienummer verplicht, ordernummer wordt niet gevraagd. ESC toont de bestaande toestellen. De keuze wordt onthouden.",
      "• ‘⬇ Laatste parameterfile ophalen’: kies één keer C:\\Users\\Public\\Documents. De app zoekt zelf elke programmamap met een submap ‘projects’ of ‘Projects’ (nu Pavis3\\projects en Pavis96NG\\Projects, later ook nieuwe) en leest die recursief. Optioneel: Downloads\\OSI-param en C:\\EEPS Files. ‘+ Map toevoegen’ voor een andere map, bv. Flap Control Center.",
      "• ‘Ander bestand kiezen’ opent in de map van het gekozen toestel en toont alleen de juiste extensie. Kerberos: eerst C:\\EEPS Files, dan Pavis3\\projects of Pavis96NG\\Projects. Andere ESC-modellen (ETS, PIL, …): Pavis. Proline: Downloads\\OSI-param, anders param. Anders de laatst gebruikte bronmap, anders param. Chrome onthoudt de map per groep.",
      "• Bronmappen staan ingeklapt. Klik op ‘Bronmappen’ om ze te openen; open of dicht wordt onthouden. ‘Toestaan’ blijft zichtbaar als de browser opnieuw toestemming vraagt.",
      "• Bestandstype per toestel (hoofdletters maken niet uit, .mhx nooit). Kerberos: alleen .kmc en .eep, gezocht in C:\\EEPS Files en in Pavis3\\projects of Pavis96NG\\Projects. Andere ESC-toestellen: .prd, .xml, .dat en .mot. Proline (ESA): alleen .xml. Tané TH400 Hermetic: geen parameterbestand; Opslaan schrijft alleen de PDF en het infobestand. Bij Opslaan komt een parameterbestand vlak in General\\Upload\\projecten\\param, met de naam Familie_Submodel_Dossier_datum. Het origineel blijft staan. Het serienummer zit nooit in de bestandsnaam.",
      "• iPhone/iPad: de app start op ESA. ESC blijft bovenaan kiesbaar; ‘Nieuw toestel’ of ‘Nieuw dossier’ zet de reeks terug op ESA. ‘Bestand kiezen’ uit Bestanden → Downloads. Zet het bestand daarna in TechTip, map General\\Upload\\projecten\\param. Ruim Downloads zelf op. De adapter-wifi heeft geen internet; TechTip uploadt pas als je weer online bent. De melding ‘open in Chrome’ blokkeert de iPhone niet.",
      "• Onder Opslaan en op het resultaat staan het mappad en het volledige pad van elk bestand (parameterbestand, PDF, infobestand; Tané heeft geen parameterbestand). Klik om te kopiëren en later in Pavis te plakken. Pavis aanvaardt geen %USERPROFILE%. Het TechTip-setupscript vult het echte pad (techtipPath). Een handmatig Windows-pad via ⚙ heeft voorrang. Zonder script én zonder handmatig pad wordt %USERPROFILE% alleen als laatste redmiddel gekopieerd. Op iPhone/iPad wordt hetzelfde Windows-pad gekopieerd.",
      "• Datum en tijd worden automatisch ingevuld.",
      "• Je naam en taal worden in deze browser onthouden. Bovenaan het formulier staat je naam met ‘Wijzigen’; de taal wissel je met NL / FR bovenaan (of via ⚙ Instellingen)."],
    result: ["Overzicht van wat er in de map werd opgeslagen.",
      "• ‘Open PDF’ toont de infofiche (ook opgeslagen in de map).",
      "• ‘Nieuw toestel’ maakt het formulier leeg; je naam blijft bewaard.",
      "• Klik op de map of op een bestandspad. ‘Gekopieerd ✓’ betekent dat het Windows-pad op het klembord staat.",
      "• ‘Naar TechTip’ mailt alle bestanden van dit dossier (parameterbestand, PDF en infobestand) via Outlook. Kies Outlook, plak het adres in Aan als dat leeg is, en verstuur. Het onderwerp moet PARAM-UPLOAD bevatten. Zonder delen worden de bestanden gedownload en opent Outlook."],
    settings: ["Wijzig hier je naam, de gekozen map of de taal.",
      "• Windows-pad: je gebruikersnaam of C:\\Users\\<naam>\\dormakaba Group\\TechTip - Documenten. Die gesynchroniseerde map heet op elke pc ‘TechTip - Documenten’. Dit handmatige pad wint van het TechTip-setupscript.",
      "• Tech-gegevens toont wat het setupscript bewaarde (naam, e-mail, PC, pad, type, datum). ‘Wissen’ verwijdert alleen die gegevens uit deze browser."]
  },
  fr: {
    title: "Aide", close: "Fermer",
    lang: ["Choisissez la langue de l'application. Vous pouvez toujours changer avec NL / FR en haut."],
    setup: ["Au premier démarrage : prénom, nom, ESA ou ESC, langue, puis les dossiers.",
      "• Technicien ESC : choisissez la bibliothèque TechTip (TechTip - Documenten ou TechTip - Documents) et C:\\Users\\Public\\Documents. Téléchargements\\OSI-param et C:\\EEPS Files sont facultatifs. Ne choisissez pas le dossier Téléchargements lui-même.",
      "• Technicien ESA : la même bibliothèque TechTip. Pas de dossier source sur le PC. ESA et ESC partagent General\\Upload\\projecten\\param.",
      "• iPhone/iPad : seulement le nom, le rôle et la langue.",
      "• « Reconfigurer » dans Paramètres ou dans cette aide relance l'assistant. Le script de configuration TechTip (v1.4) fait la configuration du PC : synchronisation OneDrive/TechTip, le dossier param reste sur cet appareil, et les raccourcis Chrome des apps dormakaba avec ?setup=. Synchronisez d'abord le dossier General ou la bibliothèque TechTip."],
    tech: ["Indiquez votre prénom et votre nom.", "• Votre nom figure comme technicien dans le PDF.", "• Conservé uniquement dans ce navigateur ; modifiable via ⚙ Paramètres."],
    folder: ["L'application écrit dans la bibliothèque SharePoint TechTip synchronisée. Le dossier local s'appelle « TechTip - Documenten » ou « TechTip - Documents ».",
      "• ESA et ESC utilisent le même dossier. Proline (ESA) : pas de numéro de série ni de commande, fichier de paramètres .xml obligatoire. Tané TH400 Hermetic (ESA) : pas de fichier de paramètres, numéro de série obligatoire, pas de numéro de commande. ESC : numéro de série et de commande obligatoires.",
      "• Choisissez la bibliothèque, pas « projecten ». L'app crée General\\Upload\\projecten\\param s'il n'existe pas. Tous les fichiers sont à plat dans param, sans sous-dossier par dossier. Synchronisez d'abord le dossier General ou la bibliothèque TechTip.",
      "• Après un redémarrage, le navigateur redemande l'autorisation. Un seul bouton « Autoriser » redonne l'accès à tous les dossiers enregistrés (partages et sources).",
      "• Chrome/Edge refuse certains dossiers système (p. ex. C:\\, Windows, Program Files ou tout le dossier utilisateur) : choisissez le dossier TechTip - Documenten ou TechTip - Documents.",
      "• Utilisez Google Chrome. Sur les ordinateurs de l'entreprise, Edge efface les réglages à la fermeture ; Firefox ne peut pas enregistrer dans un dossier."],
    form: ["Complétez les données de l'appareil et choisissez le fichier de paramètres.",
      "• Nouveau dossier : indiquez simplement le numéro de dossier.",
      "• Ouvrir un dossier existant : cliquez sur 🔍 « Rechercher un dossier existant » et tapez le n° de dossier, la famille, le modèle, le n° de série ou de commande. Choisissez une ligne à la souris ou avec ↑ ↓ et Entrée : tous les champs sont remplis et les fichiers de paramètres existants sont affichés. Choisissez ensuite seulement le nouveau fichier et cliquez sur Enregistrer.",
      "• Un nouveau clic sur 🔍 ou sur ✕ (ou Échap) ferme la recherche. « Nouveau dossier » vide le formulaire. « ↻ Actualiser » relit le dossier (p. ex. après des modifications de collègues via TechTip).",
      "• La famille et le sous-modèle déterminent le nom du fichier, pas un sous-dossier. Modèle absent ? Choisissez « Autre… ».",
      "• Le numéro de dossier, la famille et le sous-modèle (aussi « Autre… ») font partie du nom de fichier. Espaces, caractères de contrôle et \\ / : * ? \" < > | deviennent « _ ». Un point ou une espace en fin de texte disparaît. Le formulaire garde ce que vous avez saisi. Le numéro de série et le numéro de commande n'entrent pas dans le nom de fichier.",
      "• Numéro de série et numéro de commande (ESC seulement) : sur la plaque signalétique, le numéro de série suit « S/N: » et le numéro de commande se trouve à côté de la date. Sur un ancien protocole Kaba vert (Werkstattabnahmeprotokoll), le numéro de série est le « Fabrik-Nr. » et le numéro de commande l'« Auftrags-Nr. ». Voir l'icône ⓘ à côté des champs. Pour ESA (Proline) ces champs sont masqués et non obligatoires ; ils n'entrent pas dans le nom de fichier, le PDF ni le fichier d'infos. Tané TH400 Hermetic (ESA) : pas de fichier de paramètres et pas de numéro de commande ; le numéro de série (« Numéro de série ») est obligatoire et figure dans le PDF et le fichier d'infos, pas dans le nom de fichier.",
      "• Si le dossier existe déjà, vous pouvez charger ses données.",
      "• Au maximum 3 fichiers de paramètres sont conservés par dossier et par type de fichier (p. ex. 3 × .xml et 3 × .cfg ; .xml et .XML sont le même type, les fichiers sans extension forment un groupe à part). Au 4e fichier d'un même type, le plus ancien de ce type est supprimé (avec avertissement préalable). Le plus récent de chaque type est « actif lors de la dernière visite ».",
      "• En haut : ESA ou ESC. ESA affiche les six systèmes Proline (ES250 Proline Easy, ES250/130 Proline, ES250/180 Proline, ES250/FST Proline, ES400 Proline et ES500 Proline) plus Tané TH400 Hermetic. Proline : pas de numéro de série ni de commande, fichier de paramètres .xml obligatoire. Tané : pas de fichier de paramètres, numéro de série obligatoire, le numéro de commande n'est pas demandé. ESC affiche les appareils existants. Le choix est mémorisé.",
      "• « ⬇ Récupérer le dernier fichier de paramètres » : choisissez une fois C:\\Users\\Public\\Documents. L'app trouve elle-même chaque dossier de programme qui contient « projects » ou « Projects » (aujourd'hui Pavis3\\projects et Pavis96NG\\Projects, plus tard aussi les nouveaux) et les lit récursivement. Facultatif : Téléchargements\\OSI-param et C:\\EEPS Files. « + Ajouter un dossier » pour un autre, p. ex. Flap Control Center.",
      "• « Choisir un autre fichier » s'ouvre dans le dossier de l'appareil choisi et ne montre que la bonne extension. Kerberos : d'abord C:\\EEPS Files, puis Pavis3\\projects ou Pavis96NG\\Projects. Autres modèles ESC (ETS, PIL, …) : Pavis. Proline : Téléchargements\\OSI-param, sinon param. Sinon le dernier dossier source utilisé, sinon param. Chrome mémorise le dossier par groupe.",
      "• Les dossiers source sont repliés. Cliquez sur « Dossiers source » pour les ouvrir ; l'état est mémorisé. « Autoriser » reste visible si le navigateur redemande l'autorisation.",
      "• Type de fichier selon l'appareil (majuscules ou minuscules, jamais .mhx). Kerberos : seulement .kmc et .eep, cherchés dans C:\\EEPS Files et dans Pavis3\\projects ou Pavis96NG\\Projects. Autres appareils ESC : .prd, .xml, .dat et .mot. Proline (ESA) : seulement .xml. Tané TH400 Hermetic : pas de fichier de paramètres ; Enregistrer n'écrit que le PDF et le fichier d'infos. À l'enregistrement un fichier de paramètres est à plat dans General\\Upload\\projecten\\param, nommé Famille_Sous-modèle_Dossier_date. L'original reste. Le numéro de série n'entre jamais dans le nom de fichier.",
      "• iPhone/iPad : l'app démarre sur ESA. ESC reste sélectionnable en haut ; « Nouvel appareil » ou « Nouveau dossier » remet la gamme sur ESA. « Choisir un fichier » depuis Fichiers → Téléchargements. Placez ensuite le fichier dans TechTip, dossier General\\Upload\\projecten\\param. Videz Téléchargements vous-même. Le Wi-Fi de l'adaptateur n'a pas Internet ; TechTip envoie les fichiers quand vous êtes de nouveau en ligne. L'avertissement « ouvrir dans Chrome » ne bloque pas l'iPhone.",
      "• Sous Enregistrer et sur l'écran de résultat figurent le dossier et le chemin complet de chaque fichier (fichier de paramètres, PDF, fichier d'infos ; Tané n'a pas de fichier de paramètres). Cliquez pour copier et coller ensuite dans Pavis. Pavis n'accepte pas %USERPROFILE%. Le script de configuration TechTip remplit le vrai chemin (techtipPath). Un chemin Windows saisi via ⚙ a la priorité. Sans script et sans saisie, %USERPROFILE% n'est copié qu'en dernier recours. Sur iPhone/iPad le même chemin Windows est copié.",
      "• La date et l'heure sont remplies automatiquement.",
      "• Votre nom et la langue sont mémorisés dans ce navigateur. En haut du formulaire figure votre nom avec « Modifier » ; changez la langue avec NL / FR en haut (ou via ⚙ Paramètres)."],
    result: ["Aperçu de ce qui a été enregistré dans le dossier.",
      "• « Ouvrir le PDF » affiche la fiche (aussi enregistrée dans le dossier).",
      "• « Nouvel appareil » vide le formulaire ; votre nom est conservé.",
      "• Cliquez sur le dossier ou sur un chemin de fichier. « Copié ✓ » signifie que le chemin Windows est dans le presse-papiers.",
      "• « Vers TechTip » envoie par Outlook tous les fichiers de ce dossier (fichier de paramètres, PDF et fichier d'infos). Choisissez Outlook, collez l'adresse dans À si c'est vide, et envoyez. L'objet doit contenir PARAM-UPLOAD. Sans partage, les fichiers sont téléchargés et Outlook s'ouvre."],
    settings: ["Modifiez ici votre nom, le dossier choisi ou la langue.",
      "• Chemin Windows : votre nom d'utilisateur ou C:\\Users\\<nom>\\dormakaba Group\\TechTip - Documenten. Ce dossier synchronisé s'appelle « TechTip - Documenten » sur chaque PC. Cette saisie manuelle l'emporte sur le script de configuration TechTip.",
      "• Données technicien affiche ce que le script a enregistré (nom, e-mail, PC, chemin, type, date). « Effacer » ne retire que ces données de ce navigateur."]
  }
};

/* Extra help sections, shown on the folder screen and on the start screen (form). */
OE.HELP_EXTRA = {
  nl: [
    "## Map controleren",
    "1. Open Verkenner. Onder je gebruikersmap staat ‘dormakaba Group’.",
    "2. Kies in de app de bibliotheek ‘TechTip - Documenten’. De app maakt zelf General\\Upload\\projecten\\param. Kies niet de map param (doe je dat toch, of kies je General, Upload of projecten, dan werkt het ook). Synchroniseer eerst de bibliotheek of de map General. Web: https://dorma.sharepoint.com/sites/TechTip/Shared Documents/General/Upload/projecten/param.",
    "3. Daarin moet General\\Upload\\projecten\\param staan, één keer, niet nog een keer daaronder. Het TechTip-setupscript houdt die map op dit apparaat als de bibliotheek gesynchroniseerd is.",
    "4. Groen vinkje naast General = staat op deze laptop. Blauw wolkje? Klik rechts op General en kies ‘Altijd op dit apparaat behouden’.",
    "5. Het synchronisatiewolkje in de taakbalk (rechtsonder) moet ‘Up-to-date’ tonen: geen rood kruisje, niet gepauzeerd.",
    "6. Test: sla een testdossier op (bv. TEST_jouwnaam) en vraag ESC_Field Support om te controleren of het zichtbaar is. Verwijder het daarna.",
    "## Firefox en de adapterpagina",
    "1. Chrome weigert de map Downloads zelf, omdat die systeembestanden bevat. Kies de submap Downloads\\OSI-param. Maak die map zelf in %USERPROFILE%\\Downloads als ze er nog niet is.",
    "2. Firefox: Instellingen → Algemeen → Bestanden en toepassingen.",
    "3. Vink ‘Altijd vragen waar bestanden moeten worden opgeslagen’ aan. Bij een download van http://192.168.10.4 kies je Downloads\\OSI-param.",
    "4. Of zet ‘Bestanden opslaan in’ op Downloads\\OSI-param.",
    "## Installeren als Chrome-app",
    "1. Open de link https://sealink68.github.io/Paramtool/ in Google Chrome (niet in Edge: Edge wist op bedrijfslaptops de instellingen bij afsluiten).",
    "2. Klik op het installatie-icoon rechts in de adresbalk en kies ‘Installeren’. Een snelkoppeling op het bureaublad wordt aangeboden.",
    "3. Gebruik voortaan het Paramtool-icoon op het bureaublad of in het startmenu. Klik rechts op het app-icoon in de taakbalk en kies ‘Aan taakbalk vastmaken’.",
    "• Optioneel, Windows-snelkoppeling: rechtsklik op het bureaublad > Nieuw > Snelkoppeling, met als doel: \"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe\" https://sealink68.github.io/Paramtool/",
    "## Offline werken",
    "1. Open de app één keer met internet (of installeer ze als app). Daarna staat alles op je laptop, ook alle productfoto’s.",
    "2. Zonder internet werkt de app gewoon (bovenaan staat dan ‘Offline’): opslaan gebeurt in de TechTip-map op je laptop, inclusief de PDF met productfoto.",
    "3. TechTip synchroniseert de bestanden vanzelf zodra je weer online bent.",
    "4. Voorwaarde: de map General moet op ‘Altijd op dit apparaat behouden’ staan (groen vinkje, zie ‘Map controleren’).",
    "5. Bewerk hetzelfde dossier niet offline op twee laptops tegelijk: er ontstaat dan een conflictkopie."
  ],
  fr: [
    "## Vérifier le dossier",
    "1. Ouvrez l'Explorateur de fichiers. Sous votre dossier utilisateur se trouve « dormakaba Group ».",
    "2. Dans l'app, choisissez la bibliothèque « TechTip - Documenten ». L'app crée elle-même General\\Upload\\projecten\\param. Ne choisissez pas le dossier param (si vous le faites quand même, ou si vous choisissez General, Upload ou projecten, cela fonctionne aussi). Synchronisez d'abord la bibliothèque ou le dossier General. Web : https://dorma.sharepoint.com/sites/TechTip/Shared Documents/General/Upload/projecten/param.",
    "3. Dedans : General\\Upload\\projecten\\param, une seule fois, pas une deuxième fois en dessous. Le script de configuration TechTip conserve ce dossier sur cet appareil si la bibliothèque est déjà synchronisée.",
    "4. Coche verte à côté de General = présent sur cet ordinateur. Nuage bleu ? Clic droit sur General, puis « Toujours conserver sur cet appareil ».",
    "5. Le nuage de synchronisation dans la barre des tâches (en bas à droite) doit indiquer « À jour » (Up-to-date) : pas de croix rouge, pas en pause.",
    "6. Test : enregistrez un dossier de test (p. ex. TEST_votrenom) et demandez à ESC_Field Support de vérifier s'il est visible. Supprimez-le ensuite.",
    "## Firefox et la page adaptateur",
    "1. Chrome refuse le dossier Téléchargements lui-même, parce qu'il contient des fichiers système. Choisissez le sous-dossier Téléchargements\\OSI-param. Créez ce dossier vous-même dans %USERPROFILE%\\Downloads s'il n'existe pas encore.",
    "2. Firefox : Paramètres → Général → Fichiers et applications.",
    "3. Cochez « Toujours demander où enregistrer les fichiers ». Pour un téléchargement depuis http://192.168.10.4, choisissez Téléchargements\\OSI-param.",
    "4. Ou réglez « Enregistrer les fichiers dans » sur Téléchargements\\OSI-param.",
    "## Installer comme app Chrome",
    "1. Ouvrez le lien https://sealink68.github.io/Paramtool/ dans Google Chrome (pas dans Edge : sur les ordinateurs de l'entreprise, Edge efface les réglages à la fermeture).",
    "2. Cliquez sur l'icône d'installation à droite dans la barre d'adresse, puis « Installer ». Un raccourci sur le bureau est proposé.",
    "3. Utilisez ensuite l'icône Paramtool sur le bureau ou dans le menu Démarrer. Clic droit sur l'icône de l'app dans la barre des tâches, puis « Épingler à la barre des tâches ».",
    "• Facultatif, raccourci Windows : clic droit sur le bureau > Nouveau > Raccourci, avec comme cible : \"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe\" https://sealink68.github.io/Paramtool/",
    "## Travailler hors ligne",
    "1. Ouvrez l'app une fois avec Internet (ou installez-la). Ensuite tout est sur votre ordinateur, y compris toutes les photos de produits.",
    "2. Sans Internet, l'app fonctionne normalement (« Hors ligne » s'affiche en haut) : l'enregistrement se fait dans le dossier TechTip de l'ordinateur, PDF avec photo du produit compris.",
    "3. TechTip synchronise les fichiers automatiquement dès que vous êtes de nouveau en ligne.",
    "4. Condition : le dossier General doit être réglé sur « Toujours conserver sur cet appareil » (coche verte, voir « Vérifier le dossier »).",
    "5. Ne modifiez pas le même dossier hors ligne sur deux ordinateurs en même temps : une copie de conflit est alors créée."
  ]
};
["nl", "fr"].forEach(function (L) { ["folder", "form"].forEach(function (sc) { OE.HELP[L][sc] = OE.HELP[L][sc].concat(OE.HELP_EXTRA[L]); }); });
