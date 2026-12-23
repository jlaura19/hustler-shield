import { useEffect, useRef, useState } from 'react'
import './App.css'
import { apiUrl } from './api.js'

const exampleLoan = {
  principal: '40000',
  upfront_fees: '4000',
  interest: '4000',
  days: '30',
}

const copy = {
  en: {
    brand: 'Hustler Shield',
    mainNavigation: 'Main navigation',
    tagline: 'BEFORE YOU BORROW',
    headline: 'Know the real cost.',
    intro: 'See what reaches you and what you will repay before you decide.',
    language: 'Language',
    english: 'English',
    swahili: 'Kiswahili',
    cost: 'Cost',
    scan: 'Scan',
    check: 'Check',
    report: 'Report',
    loanDetails: 'Loan details',
    principal: 'Advertised loan amount',
    upfrontFees: 'Fees deducted upfront',
    repaymentFees: 'Interest and fees at repayment',
    days: 'Loan term in days',
    kes: 'KES',
    calculate: 'Calculate cost',
    calculating: 'Calculating…',
    exampleLabel: 'Illustrative persona (fictional)',
    tryExample: 'Try Amina’s example',
    exampleDetails: 'KES 40,000 amount · KES 4,000 upfront fee · 30 days',
    receive: 'You receive',
    repay: 'but repay',
    totalCost: 'Total cost',
    termCost: 'Cost over term',
    annualisedCost: 'Annualised cost (simple)',
    riskLevel: 'Cost level',
    risk: {
      low: 'Low cost',
      high: 'High cost',
      very_high: 'Very high cost',
      extremely_high: 'Extremely high cost',
    },
    riskHelp:
      'This estimate uses the amounts entered and simple annualisation over 365 days.',
    invalidLoan:
      'Enter a positive loan amount and term. Upfront fees must be less than the loan amount.',
    apiError: 'The calculator could not be reached. Check that the backend is running.',
    scanTitle: 'Review app permissions',
    scanDescription:
      'Check the permissions declared in an APK before installing it.',
    chooseApk: 'Choose an APK file',
    scanButton: 'Analyze APK',
    scanning: 'Uploading and analyzing APK…',
    scanPrivacy:
      'The APK is held temporarily for analysis and deleted immediately afterward. It is not stored. Hustler Shield collects no personal data; hosting providers may log technical connection metadata.',
    scanLimit: 'Maximum file size: 50 MB.',
    scanError: 'The APK could not be analyzed. Please check the file and try again.',
    scanFileType: 'Choose a file ending in .apk.',
    scanFileTooLarge: 'The APK must be 50 MB or smaller.',
    scanResult: 'Permission review',
    scanScore: 'Permission risk score',
    permissionRisk: {
      low: 'Low permission risk',
      moderate: 'Moderate permission risk',
      high: 'High permission risk',
      very_high: 'Very high permission risk',
    },
    requestedPermissions: 'Permissions requested',
    flaggedPermissions: 'Permissions to review',
    noFlaggedPermissions: 'No recognized higher-risk permissions were found.',
    scanCaution:
      'This checks declared permissions only. It is not a malware scan or a guarantee that an app is safe.',
    scanNoFile: 'Choose an APK file before starting the scan.',
    scanUploadError: 'The upload limit was reached. Try again in a minute.',
    permissionCombinationBonus:
      'Contacts combined with SMS or call-history access add 10 heuristic points.',
    checkTitle: 'Check a lender',
    checkDescription: 'Search the CBK digital credit provider directory.',
    lenderName: 'Lender or app name',
    lenderPlaceholder: 'Enter the name shown in the app',
    checkLender: 'Check directory',
    checkingLender: 'Checking…',
    lenderRequired: 'Enter a lender or app name.',
    lenderCheckError: 'The directory check could not be completed. Try again.',
    listedStatus: 'A likely match was found in the directory.',
    possibleStatus: 'Possible directory match. Compare the details carefully.',
    notFoundStatus: 'Not found in the CBK digital credit provider directory.',
    companyName: 'Company',
    tradingName: 'Trading name',
    licensedDate: 'Date licensed in this directory',
    similarity: 'Name similarity',
    alternatives: 'Other possible matches',
    explainButton: 'Explain these results',
    explaining: 'Preparing explanation…',
    explainNeedsResults:
      'To create a combined explanation, calculate a loan cost and scan an APK first.',
    explainError: 'The explanation could not be generated. Check your API key and try again.',
    explanationTitle: 'Plain-language explanation',
    geminiNotConfigured: 'Add your Gemini API key to the local .env file to enable explanations.',
    geminiPrivacy:
      'If you request an explanation, the loan summary, permission summary, and lender name are sent to Google Gemini. The APK is not sent.',
    explainRateLimited: 'Explanation limit reached. Try again in a minute.',
    listLastUpdated: 'List last updated:',
    directoryScope:
      'This directory covers CBK digital credit providers only. Banks, SACCOs, and microfinance institutions are regulated separately.',
    directoryNotFound:
      'Not found in the CBK digital credit provider directory.',
    directoryLoading: 'Loading directory information…',
    directoryError: 'Directory information is unavailable. Try again later.',
    reportTitle: 'Report an app',
    reportDescription: 'Tell us about a loan app that treated you unfairly.',
    reportAppName: 'App name',
    reportAppPlaceholder: 'e.g. the name shown on your phone',
    reportPackageName: 'Package name (optional)',
    reportLenderName: 'Lender or company name (optional)',
    reportIssuesLegend: 'What happened? Choose all that apply.',
    reportIssues: {
      hidden_fees: 'Hidden or unexpected fees',
      harassment: 'Threats, shaming or harassment',
      contacts_access: 'Contacted people in my phone',
      not_in_directory: 'Not in the CBK digital credit provider directory',
      data_misuse: 'Misused my personal data',
      other: 'Something else',
    },
    reportDetails: 'Details (optional)',
    reportDetailsHelp:
      'Do not include names, phone numbers or ID numbers. Phone numbers and emails are removed automatically.',
    reportPrefill: 'Use scanned app details',
    reportSubmit: 'Send report',
    reportSubmitting: 'Sending…',
    reportNeedsIssue: 'Choose at least one thing that happened.',
    reportError: 'The report could not be sent. Check the details and try again.',
    reportRateLimited: 'Report limit reached. Try again in a minute.',
    reportThanks: 'Report received',
    reportReference: 'Reference',
    reportAnother: 'Report another app',
    reportPrivacy:
      'Reports are kept for review and are not published. No account or contact details are collected. A report is not a finding that a lender broke the law.',
    reportHelp:
      'If you are being harassed, you can also complain to the Central Bank of Kenya or the Office of the Data Protection Commissioner.',
    privacy:
      'For this calculator, only the loan figures you enter are sent to the API. No account or personal details are required.',
  },
  sw: {
    brand: 'Hustler Shield',
    mainNavigation: 'Urambazaji mkuu',
    tagline: 'KABLA YA KUKOPA',
    headline: 'Jua gharama halisi.',
    intro: 'Angalia kiasi utakachopokea na utakacholipa kabla ya kuamua.',
    language: 'Lugha',
    english: 'English',
    swahili: 'Kiswahili',
    cost: 'Gharama',
    scan: 'Changanua',
    check: 'Kagua',
    report: 'Ripoti',
    loanDetails: 'Maelezo ya mkopo',
    principal: 'Kiasi cha mkopo kilichotangazwa',
    upfrontFees: 'Ada zinazokatwa mapema',
    repaymentFees: 'Riba na ada wakati wa kulipa',
    days: 'Muda wa mkopo kwa siku',
    kes: 'KES',
    calculate: 'Hesabu gharama',
    calculating: 'Inahesabu…',
    exampleLabel: 'Illustrative persona (fictional) — mfano wa kubuni (si mtu halisi)',
    tryExample: 'Jaribu mfano wa Amina',
    exampleDetails: 'Kiasi KES 40,000 · Ada ya mapema KES 4,000 · siku 30',
    receive: 'Unapokea',
    repay: 'lakini unalipa',
    totalCost: 'Gharama yote',
    termCost: 'Gharama kwa muda wa mkopo',
    annualisedCost: 'Gharama ya mwaka (hesabu rahisi)',
    riskLevel: 'Kiwango cha gharama',
    risk: {
      low: 'Gharama ndogo',
      high: 'Gharama kubwa',
      very_high: 'Gharama kubwa sana',
      extremely_high: 'Gharama ya juu kupita kiasi',
    },
    riskHelp:
      'Makadirio haya yanatumia kiasi ulichoingiza na hesabu rahisi ya siku 365.',
    invalidLoan:
      'Weka kiasi na muda wa mkopo ulio zaidi ya sifuri. Ada za mapema lazima ziwe chini ya kiasi cha mkopo.',
    apiError: 'Kikokotoo hakipatikani. Hakikisha seva ya nyuma inaendelea.',
    scanTitle: 'Kagua ruhusa za programu',
    scanDescription:
      'Kagua ruhusa zilizotangazwa kwenye APK kabla ya kuisakinisha.',
    chooseApk: 'Chagua faili ya APK',
    scanButton: 'Changanua APK',
    scanning: 'Inapakia na kuchanganua APK…',
    scanPrivacy:
      'APK huhifadhiwa kwa muda wa uchanganuzi pekee kisha hufutwa mara moja. Haihifadhiwi. Hustler Shield haikusanyi taarifa binafsi; mtoa huduma wa upangishaji anaweza kuhifadhi kumbukumbu za kiufundi za muunganisho.',
    scanLimit: 'Ukubwa wa juu wa faili: MB 50.',
    scanError: 'APK haikuweza kuchanganuliwa. Kagua faili na ujaribu tena.',
    scanFileType: 'Chagua faili inayoishia na .apk.',
    scanFileTooLarge: 'APK lazima iwe na ukubwa wa MB 50 au chini.',
    scanResult: 'Ukaguzi wa ruhusa',
    scanScore: 'Alama ya hatari ya ruhusa',
    permissionRisk: {
      low: 'Hatari ndogo ya ruhusa',
      moderate: 'Hatari ya wastani ya ruhusa',
      high: 'Hatari kubwa ya ruhusa',
      very_high: 'Hatari kubwa sana ya ruhusa',
    },
    requestedPermissions: 'Ruhusa zilizoombwa',
    flaggedPermissions: 'Ruhusa za kuzingatia',
    noFlaggedPermissions: 'Hakuna ruhusa zinazojulikana zenye hatari kubwa zilizopatikana.',
    scanCaution:
      'Ukaguzi huu hutazama ruhusa zilizotangazwa pekee. Si uchunguzi wa programu hasidi wala dhamana ya usalama.',
    scanNoFile: 'Chagua APK kabla ya kuanza uchanganuzi.',
    scanUploadError: 'Kikomo cha upakiaji kimefikiwa. Jaribu tena baada ya dakika moja.',
    permissionCombinationBonus:
      'Ruhusa ya anwani pamoja na SMS au historia ya simu huongeza pointi 10 za makadirio.',
    checkTitle: 'Kagua mkopeshaji',
    checkDescription: 'Tafuta jina la mkopeshaji kwenye saraka ya CBK ya watoa mikopo ya kidijitali.',
    lenderName: 'Jina la mkopeshaji au programu',
    lenderPlaceholder: 'Weka jina linaloonekana kwenye programu',
    checkLender: 'Kagua saraka',
    checkingLender: 'Inakagua…',
    lenderRequired: 'Weka jina la mkopeshaji au programu.',
    lenderCheckError: 'Ukaguzi wa saraka haukukamilika. Jaribu tena.',
    listedStatus: 'Jina linalofanana limepatikana kwenye saraka.',
    possibleStatus: 'Huenda jina linafanana na lililo kwenye saraka. Linganisha maelezo kwa makini.',
    notFoundStatus: 'Haikupatikana katika saraka ya CBK ya watoa mikopo ya kidijitali.',
    companyName: 'Kampuni',
    tradingName: 'Jina la biashara',
    licensedDate: 'Tarehe ya leseni kwenye saraka hii',
    similarity: 'Kufanana kwa majina',
    alternatives: 'Majina mengine yanayoweza kufanana',
    explainButton: 'Eleza matokeo haya',
    explaining: 'Inaandaa maelezo…',
    explainNeedsResults:
      'Ili kupata maelezo ya pamoja, hesabu gharama ya mkopo na uchanganue APK kwanza.',
    explainError: 'Maelezo hayakuweza kutengenezwa. Kagua ufunguo wa API na ujaribu tena.',
    explanationTitle: 'Maelezo kwa lugha rahisi',
    geminiNotConfigured: 'Weka ufunguo wako wa Gemini kwenye faili la .env ili kuwezesha maelezo.',
    geminiPrivacy:
      'Ukiomba maelezo, muhtasari wa mkopo, ruhusa na jina la mkopeshaji hutumwa kwa Google Gemini. APK haitumwi.',
    explainRateLimited: 'Kikomo cha maelezo kimefikiwa. Jaribu tena baada ya dakika moja.',
    listLastUpdated: 'Orodha ilisasishwa mwisho:',
    directoryScope:
      'Orodha hii inahusu watoa mikopo ya kidijitali wa CBK pekee. Benki, SACCO na taasisi za mikopo midogo zinasimamiwa kando.',
    directoryNotFound:
      'Haikupatikana katika saraka ya CBK ya watoa mikopo ya kidijitali.',
    directoryLoading: 'Inapakia maelezo ya saraka…',
    directoryError: 'Maelezo ya saraka hayapatikani. Jaribu tena baadaye.',
    reportTitle: 'Ripoti programu',
    reportDescription: 'Tueleze kuhusu programu ya mkopo iliyokutendea isivyo haki.',
    reportAppName: 'Jina la programu',
    reportAppPlaceholder: 'mf. jina linaloonekana kwenye simu yako',
    reportPackageName: 'Jina la kifurushi (si lazima)',
    reportLenderName: 'Jina la mkopeshaji au kampuni (si lazima)',
    reportIssuesLegend: 'Nini kilitokea? Chagua vyote vinavyohusika.',
    reportIssues: {
      hidden_fees: 'Ada zilizofichwa au zisizotarajiwa',
      harassment: 'Vitisho, kuaibishwa au unyanyasaji',
      contacts_access: 'Waliwasiliana na watu walio kwenye simu yangu',
      not_in_directory: 'Haimo kwenye orodha ya CBK ya watoa mikopo ya kidijitali',
      data_misuse: 'Walitumia vibaya taarifa zangu binafsi',
      other: 'Jambo lingine',
    },
    reportDetails: 'Maelezo (si lazima)',
    reportDetailsHelp:
      'Usiweke majina, nambari za simu wala nambari za kitambulisho. Nambari za simu na barua pepe huondolewa kiotomatiki.',
    reportPrefill: 'Tumia maelezo ya programu iliyochanganuliwa',
    reportSubmit: 'Tuma ripoti',
    reportSubmitting: 'Inatuma…',
    reportNeedsIssue: 'Chagua angalau jambo moja lililotokea.',
    reportError: 'Ripoti haikuweza kutumwa. Kagua maelezo na ujaribu tena.',
    reportRateLimited: 'Kikomo cha ripoti kimefikiwa. Jaribu tena baada ya dakika moja.',
    reportThanks: 'Ripoti imepokelewa',
    reportReference: 'Nambari ya kumbukumbu',
    reportAnother: 'Ripoti programu nyingine',
    reportPrivacy:
      'Ripoti huhifadhiwa kwa ukaguzi na hazichapishwi. Hakuna akaunti wala maelezo ya mawasiliano yanayokusanywa. Ripoti si uamuzi kwamba mkopeshaji amevunja sheria.',
    reportHelp:
      'Ikiwa unanyanyaswa, unaweza pia kuwasilisha malalamiko kwa Benki Kuu ya Kenya au Ofisi ya Kamishna wa Ulinzi wa Data.',
    privacy:
      'Kwa kikokotoo hiki, nambari za mkopo pekee ndizo zinazotumwa kwa API. Akaunti au maelezo binafsi hayahitajiki.',
  },
}

const emptyReport = {
  app_name: '',
  package_name: '',
  lender_name: '',
  issues: [],
  description: '',
}

const reportIssueIds = [
  'hidden_fees',
  'harassment',
  'contacts_access',
  'not_in_directory',
  'data_misuse',
  'other',
]

const navItems = [
  { id: 'cost', icon: '◉' },
  { id: 'scan', icon: '⌕' },
  { id: 'check', icon: '✓' },
  { id: 'report', icon: '+' },
]

function formatKes(value, language) {
  return new Intl.NumberFormat(language === 'sw' ? 'sw-KE' : 'en-KE', {
    style: 'currency',
    currency: 'KES',
    currencyDisplay: 'code',
    maximumFractionDigits: 2,
  }).format(value)
}

function App() {
  const [language, setLanguage] = useState('en')
  const [activeTab, setActiveTab] = useState('cost')
  const [form, setForm] = useState({
    principal: '',
    upfront_fees: '0',
    interest: '',
    days: '',
  })
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [directoryStatus, setDirectoryStatus] = useState(null)
  const [directoryLoading, setDirectoryLoading] = useState(false)
  const [directoryError, setDirectoryError] = useState('')
  const [lenderName, setLenderName] = useState('')
  const [licenceResult, setLicenceResult] = useState(null)
  const [licenceLoading, setLicenceLoading] = useState(false)
  const [licenceError, setLicenceError] = useState('')
  const [explanation, setExplanation] = useState('')
  const [explanationLoading, setExplanationLoading] = useState(false)
  const [explanationError, setExplanationError] = useState('')
  const [scanFile, setScanFile] = useState(null)
  const [scanResult, setScanResult] = useState(null)
  const [scanError, setScanError] = useState('')
  const [scanLoading, setScanLoading] = useState(false)
  const [report, setReport] = useState(emptyReport)
  const [reportLoading, setReportLoading] = useState(false)
  const [reportError, setReportError] = useState('')
  const [reportReceipt, setReportReceipt] = useState(null)
  // One live region that is always on the page: screen readers reliably read
  // updates to an existing region, but often skip regions that appear with content.
  const [announcement, setAnnouncement] = useState('')
  const mainRef = useRef(null)
  const isFirstRender = useRef(true)

  // Move focus to the new screen after a tab change so keyboard and screen-reader
  // users start at its content instead of staying on the bottom navigation.
  useEffect(() => {
    if (isFirstRender.current) {
      isFirstRender.current = false
      return
    }
    mainRef.current?.focus()
    window.scrollTo(0, 0)
  }, [activeTab])
  const t = copy[language]

  useEffect(() => {
    document.documentElement.lang = language
  }, [language])

  useEffect(() => {
    if (activeTab !== 'check') return undefined

    let cancelled = false
    async function loadDirectoryStatus() {
      setDirectoryLoading(true)
      setDirectoryError('')
      try {
        const response = await fetch(apiUrl('/api/licensed-lenders/status'))
        if (!response.ok) throw new Error(t.directoryError)
        const data = await response.json()
        if (
          typeof data.last_updated !== 'string' ||
          typeof data.scope_notice !== 'string' ||
          typeof data.not_found_message !== 'string'
        ) {
          throw new Error(t.directoryError)
        }
        if (!cancelled) setDirectoryStatus(data)
      } catch (requestError) {
        if (!cancelled) {
          setDirectoryError(
            requestError instanceof Error
              ? requestError.message
              : t.directoryError,
          )
        }
      } finally {
        if (!cancelled) setDirectoryLoading(false)
      }
    }

    loadDirectoryStatus()
    return () => {
      cancelled = true
    }
  }, [activeTab, t.directoryError])

  async function calculate(values) {
    const loan = {
      principal: Number(values.principal),
      upfront_fees: Number(values.upfront_fees),
      interest: Number(values.interest),
      days: Number(values.days),
    }

    if (
      !Number.isFinite(loan.principal) ||
      loan.principal <= 0 ||
      !Number.isFinite(loan.upfront_fees) ||
      loan.upfront_fees < 0 ||
      loan.upfront_fees >= loan.principal ||
      !Number.isFinite(loan.interest) ||
      loan.interest < 0 ||
      !Number.isInteger(loan.days) ||
      loan.days <= 0
    ) {
      setResult(null)
      setError(t.invalidLoan)
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(apiUrl('/api/cost'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loan),
      })

      if (!response.ok) {
        throw new Error(response.status === 422 ? t.invalidLoan : t.apiError)
      }

      const data = await response.json()
      if (typeof data.annualised_cost_percent !== 'number') {
        throw new Error(t.apiError)
      }
      setResult(data)
      setAnnouncement(
        `${t.receive} ${formatKes(data.amount_received, language)} ${t.repay} ${formatKes(data.total_repaid, language)}. ${t.risk[data.risk_level]}.`,
      )
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : t.apiError)
    } finally {
      setLoading(false)
    }
  }

  function handleChange(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
    setResult(null)
    setError('')
  }

  function handleSubmit(event) {
    event.preventDefault()
    calculate(form)
  }

  function handleExample() {
    setActiveTab('cost')
    setForm(exampleLoan)
    calculate(exampleLoan)
  }

  async function handleScan(event) {
    event.preventDefault()
    if (!scanFile) {
      setScanError(t.scanNoFile)
      return
    }
    if (!scanFile.name.toLowerCase().endsWith('.apk')) {
      setScanError(t.scanFileType)
      return
    }
    if (scanFile.size > 50 * 1024 * 1024) {
      setScanError(t.scanFileTooLarge)
      return
    }

    setScanLoading(true)
    setScanError('')
    setScanResult(null)
    const body = new FormData()
    body.append('file', scanFile)

    try {
      const response = await fetch(apiUrl('/api/scan'), {
        method: 'POST',
        body,
      })
      if (!response.ok) {
        if (response.status === 429) throw new Error(t.scanUploadError)
        throw new Error(t.scanError)
      }
      const data = await response.json()
      if (
        typeof data.risk_score !== 'number' ||
        typeof data.risk_level !== 'string' ||
        !Array.isArray(data.flagged_permissions)
      ) {
        throw new Error(t.scanError)
      }
      setScanResult(data)
      setAnnouncement(
        `${t.scanScore}: ${data.risk_score}/100. ${t.permissionRisk[data.risk_level] || ''}`,
      )
    } catch (requestError) {
      setScanError(requestError instanceof Error ? requestError.message : t.scanError)
    } finally {
      setScanLoading(false)
    }
  }

  async function handleLicenceCheck(event) {
    event.preventDefault()
    const name = lenderName.trim()
    if (!name) {
      setLicenceError(t.lenderRequired)
      return
    }

    setLicenceLoading(true)
    setLicenceError('')
    setLicenceResult(null)
    setExplanation('')
    setExplanationError('')
    try {
      const response = await fetch(apiUrl('/api/licence-check'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lender_name: name }),
      })
      if (!response.ok) throw new Error(t.lenderCheckError)
      const data = await response.json()
      if (
        typeof data.match_status !== 'string' ||
        typeof data.not_found_message !== 'string'
      ) {
        throw new Error(t.lenderCheckError)
      }
      setLicenceResult(data)
      setAnnouncement(
        data.match_status === 'listed'
          ? t.listedStatus
          : data.match_status === 'possible_match'
            ? t.possibleStatus
            : t.notFoundStatus,
      )
    } catch (requestError) {
      setLicenceError(requestError instanceof Error ? requestError.message : t.lenderCheckError)
    } finally {
      setLicenceLoading(false)
    }
  }

  async function handleExplain() {
    if (!result || !scanResult || !licenceResult) return

    setExplanationLoading(true)
    setExplanationError('')
    setExplanation('')
    try {
      const response = await fetch(apiUrl('/api/explain'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          cost_result: result,
          scan_result: scanResult,
          licence_result: licenceResult,
          language,
        }),
      })
      const data = await response.json()
      if (!response.ok) {
        if (response.status === 429) throw new Error(t.explainRateLimited)
        if (response.status === 503 && typeof data.detail === 'string') {
          throw new Error(t.geminiNotConfigured)
        }
        throw new Error(t.explainError)
      }
      if (typeof data.verdict !== 'string' || !data.verdict.trim()) {
        throw new Error(t.explainError)
      }
      setExplanation(data.verdict)
      setAnnouncement(t.explanationTitle)
    } catch (requestError) {
      setExplanationError(
        requestError instanceof Error ? requestError.message : t.explainError,
      )
    } finally {
      setExplanationLoading(false)
    }
  }

  function handleReportChange(event) {
    const { name, value } = event.target
    setReport((current) => ({ ...current, [name]: value }))
    setReportError('')
  }

  function handleReportIssue(event) {
    const { value, checked } = event.target
    setReport((current) => ({
      ...current,
      issues: checked
        ? [...current.issues, value]
        : current.issues.filter((issue) => issue !== value),
    }))
    setReportError('')
  }

  function handleReportPrefill() {
    setReport((current) => ({
      ...current,
      app_name: scanResult?.app_name || current.app_name,
      package_name: scanResult?.package_name || current.package_name,
      lender_name: lenderName.trim() || current.lender_name,
    }))
  }

  async function handleReportSubmit(event) {
    event.preventDefault()
    if (report.issues.length === 0) {
      setReportError(t.reportNeedsIssue)
      return
    }

    setReportLoading(true)
    setReportError('')
    try {
      const payload = {
        app_name: report.app_name.trim(),
        issues: report.issues,
      }
      for (const key of ['package_name', 'lender_name', 'description']) {
        const value = report[key].trim()
        if (value) payload[key] = value
      }
      const response = await fetch(apiUrl('/api/report'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (response.status === 429) throw new Error(t.reportRateLimited)
      if (!response.ok) throw new Error(t.reportError)
      const data = await response.json()
      if (typeof data.id !== 'string') throw new Error(t.reportError)
      setReportReceipt(data)
      setAnnouncement(`${t.reportThanks}. ${t.reportReference}: ${data.id}`)
      setReport(emptyReport)
    } catch (requestError) {
      setReportError(requestError instanceof Error ? requestError.message : t.reportError)
    } finally {
      setReportLoading(false)
    }
  }

  const riskLevel = result?.risk_level
  const meterValue = result
    ? Math.min(result.annualised_cost_percent, 300)
    : 0

  return (
    <div className="app-shell">
      <header className="top-bar">
        <button className="brand" type="button" onClick={() => setActiveTab('cost')}>
          <span className="brand-mark" aria-hidden="true">H</span>
          <span>{t.brand}</span>
        </button>
        <div className="language-control" role="group" aria-label={t.language}>
          <button
            type="button"
            className={language === 'en' ? 'selected' : ''}
            aria-pressed={language === 'en'}
            onClick={() => setLanguage('en')}
          >
            {t.english}
          </button>
          <button
            type="button"
            className={language === 'sw' ? 'selected' : ''}
            aria-pressed={language === 'sw'}
            onClick={() => setLanguage('sw')}
          >
            {t.swahili}
          </button>
        </div>
      </header>

      <p className="sr-only" role="status" aria-live="polite">{announcement}</p>
      <main id="main-content" ref={mainRef} tabIndex={-1}>
        {activeTab === 'cost' ? (
          <>
            <section className="intro">
              <p className="eyebrow">{t.tagline}</p>
              <h1>{t.headline}</h1>
              <p className="intro-copy">{t.intro}</p>
            </section>

            <section className="calculator-card" aria-labelledby="loan-details">
              <div className="card-heading">
                <span className="section-icon" aria-hidden="true">01</span>
                <h2 id="loan-details">{t.loanDetails}</h2>
              </div>

              <form onSubmit={handleSubmit}>
                <label className="field">
                  <span>{t.principal}</span>
                  <span className="input-wrap">
                    <span className="currency-prefix">{t.kes}</span>
                    <input
                      name="principal"
                      type="number"
                      inputMode="decimal"
                      min="0.01"
                      step="0.01"
                      value={form.principal}
                      onChange={handleChange}
                      required
                    />
                  </span>
                </label>

                <label className="field">
                  <span>{t.upfrontFees}</span>
                  <span className="input-wrap">
                    <span className="currency-prefix">{t.kes}</span>
                    <input
                      name="upfront_fees"
                      type="number"
                      inputMode="decimal"
                      min="0"
                      step="0.01"
                      value={form.upfront_fees}
                      onChange={handleChange}
                      required
                    />
                  </span>
                </label>

                <label className="field">
                  <span>{t.repaymentFees}</span>
                  <span className="input-wrap">
                    <span className="currency-prefix">{t.kes}</span>
                    <input
                      name="interest"
                      type="number"
                      inputMode="decimal"
                      min="0"
                      step="0.01"
                      value={form.interest}
                      onChange={handleChange}
                      required
                    />
                  </span>
                </label>

                <label className="field">
                  <span>{t.days}</span>
                  <span className="input-wrap days-input">
                    <input
                      name="days"
                      type="number"
                      inputMode="numeric"
                      aria-label={t.days}
                      min="1"
                      step="1"
                      value={form.days}
                      onChange={handleChange}
                      required
                    />
                    <span className="days-suffix">{language === 'en' ? 'days' : 'siku'}</span>
                  </span>
                </label>

                {error && (
                  <p className="error-message" role="alert">
                    {error}
                  </p>
                )}

                <button className="primary-button" type="submit" disabled={loading}>
                  {loading ? t.calculating : t.calculate}
                  <span aria-hidden="true">→</span>
                </button>
              </form>

              <div className="example-box">
                <div>
                  <p className="fiction-label">{t.exampleLabel}</p>
                  <p className="example-details">{t.exampleDetails}</p>
                </div>
                <button
                  type="button"
                  className="example-button"
                  onClick={handleExample}
                  disabled={loading}
                >
                  {t.tryExample}
                </button>
              </div>
            </section>

            {result && (
              <section className={`result-card risk-${riskLevel}`}>
                <div className="result-heading">
                  <div>
                    <p className="result-kicker">{t.receive}</p>
                    <p className="summary">
                      <strong>{formatKes(result.amount_received, language)}</strong>
                      <span>{t.repay}</span>
                      <strong>{formatKes(result.total_repaid, language)}</strong>
                    </p>
                  </div>
                  <div className="risk-pill">
                    <span className="risk-dot" aria-hidden="true" />
                    {t.risk[riskLevel]}
                  </div>
                </div>

                <div className="meter-track">
                  <div
                    className="meter-fill"
                    role="meter"
                    aria-label={t.annualisedCost}
                    aria-valuemin="0"
                    aria-valuemax="300"
                    aria-valuenow={meterValue}
                    aria-valuetext={`${result.annualised_cost_percent}%`}
                    style={{ width: `${(meterValue / 300) * 100}%` }}
                  />
                </div>
                <p className="meter-caption">{t.riskHelp}</p>

                <div className="result-grid">
                  <div className="result-metric">
                    <span>{t.totalCost}</span>
                    <strong>{formatKes(result.total_cost, language)}</strong>
                  </div>
                  <div className="result-metric">
                    <span>{t.termCost}</span>
                    <strong>{result.cost_percent_over_term}%</strong>
                  </div>
                  <div className="result-metric annualised-metric">
                    <span>{t.annualisedCost}</span>
                    <strong>{result.annualised_cost_percent}%</strong>
                  </div>
                </div>
              </section>
            )}

            <p className="privacy-note">
              <span aria-hidden="true">●</span>
              {t.privacy}
            </p>
          </>
        ) : activeTab === 'scan' ? (
          <section className="placeholder-card scan-card" aria-labelledby="scan-title">
            <span className="section-icon" aria-hidden="true">02</span>
            <p className="eyebrow">{t.scanTitle}</p>
            <h1 id="scan-title">{t.scanDescription}</h1>
            <form className="scan-form" onSubmit={handleScan}>
              <label className="field" htmlFor="apk-file">
                <span>{t.chooseApk}</span>
                <input
                  id="apk-file"
                  className="file-input"
                  type="file"
                  accept=".apk,application/vnd.android.package-archive"
                  onChange={(event) => {
                    setScanFile(event.target.files?.[0] || null)
                    setScanError('')
                    setScanResult(null)
                  }}
                />
              </label>
              <p className="scan-limit">{t.scanLimit}</p>
              {scanError && <p className="error-message" role="alert">{scanError}</p>}
              <button className="primary-button" type="submit" disabled={scanLoading}>
                {scanLoading ? t.scanning : t.scanButton}
                {!scanLoading && <span aria-hidden="true">→</span>}
              </button>
            </form>

            {scanLoading && (
              <p className="scan-progress" role="status" aria-live="polite">
                {t.scanning}
              </p>
            )}
            {scanResult && (
              <section className={`scan-result risk-${scanResult.risk_level}`}>
                <h2>{t.scanResult}: {scanResult.app_name}</h2>
                {scanResult.package_name && <p className="package-name">{scanResult.package_name}</p>}
                <p className="scan-score">
                  {t.scanScore}: <strong>{scanResult.risk_score}/100</strong>
                  {' · '}
                  {t.permissionRisk[scanResult.risk_level] || scanResult.risk_level}
                </p>
                {scanResult.combination_bonus > 0 && (
                  <p className="scan-caution">{t.permissionCombinationBonus}</p>
                )}
                <p className="permission-count">
                  {t.requestedPermissions}: {scanResult.requested_permissions.length}
                </p>
                <h3>{t.flaggedPermissions}</h3>
                {scanResult.flagged_permissions.length > 0 ? (
                  <ul className="permission-list">
                    {scanResult.flagged_permissions.map((permission) => (
                      <li key={permission.permission}>
                        <strong>{permission.short_name}</strong>
                        <p>{permission.explanation}</p>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p>{t.noFlaggedPermissions}</p>
                )}
              </section>
            )}
            <p className="scan-caution">{t.scanCaution}</p>
            <p className="scan-privacy">{t.scanPrivacy}</p>
          </section>
        ) : activeTab === 'check' ? (
          <section className="placeholder-card check-card" aria-labelledby="check-title">
            <span className="section-icon" aria-hidden="true">03</span>
            <p className="eyebrow">{t.checkTitle}</p>
            <h1 id="check-title">{t.checkDescription}</h1>

            <form className="check-form" onSubmit={handleLicenceCheck}>
              <label className="field" htmlFor="lender-name">
                <span>{t.lenderName}</span>
                <input
                  id="lender-name"
                  className="text-input"
                  type="text"
                  autoComplete="organization"
                  maxLength="200"
                  placeholder={t.lenderPlaceholder}
                  value={lenderName}
                  onChange={(event) => {
                    setLenderName(event.target.value)
                    setLicenceError('')
                  }}
                  required
                />
              </label>
              {licenceError && (
                <p className="error-message" role="alert">{licenceError}</p>
              )}
              <button
                className="primary-button"
                type="submit"
                disabled={licenceLoading}
              >
                {licenceLoading ? t.checkingLender : t.checkLender}
              </button>
            </form>

            {directoryLoading && <p role="status">{t.directoryLoading}</p>}
            {directoryError && <p className="error-message">{directoryError}</p>}
            {directoryStatus && (
              <div className="directory-status" aria-live="polite">
                <strong>
                  {t.listLastUpdated}{' '}
                  {new Intl.DateTimeFormat(language === 'sw' ? 'sw-KE' : 'en-KE', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric',
                    timeZone: 'UTC',
                  }).format(new Date(`${directoryStatus.last_updated}T00:00:00Z`))}
                </strong>
                <p>{t.directoryScope}</p>
              </div>
            )}

            {licenceResult && (
              <section className="directory-status licence-result">
                <strong>
                  {licenceResult.match_status === 'listed'
                    ? t.listedStatus
                    : licenceResult.match_status === 'possible_match'
                      ? t.possibleStatus
                      : t.notFoundStatus}
                </strong>
                {licenceResult.best_match && (
                  <div className="provider-match">
                    <p>
                      <strong>{t.companyName}:</strong>{' '}
                      {licenceResult.best_match.company_name}
                    </p>
                    {licenceResult.best_match.trading_name && (
                      <p>
                        <strong>{t.tradingName}:</strong>{' '}
                        {licenceResult.best_match.trading_name}
                      </p>
                    )}
                    {licenceResult.best_match.date_licensed && (
                      <p>
                        <strong>{t.licensedDate}:</strong>{' '}
                        {licenceResult.best_match.date_licensed}
                      </p>
                    )}
                    <p>
                      <strong>{t.similarity}:</strong>{' '}
                      {licenceResult.best_match.similarity}%
                    </p>
                  </div>
                )}
                {licenceResult.alternatives?.length > 0 && (
                  <div>
                    <strong>{t.alternatives}</strong>
                    <ul>
                      {licenceResult.alternatives.map((candidate) => (
                        <li key={candidate.company_name}>
                          {candidate.company_name}
                          {candidate.trading_name
                            ? ` (${candidate.trading_name})`
                            : ''}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {result && scanResult ? (
                  <div className="explanation-actions">
                    <p className="explain-help">{t.geminiPrivacy}</p>
                    <button
                      type="button"
                      className="example-button"
                      onClick={handleExplain}
                      disabled={explanationLoading}
                    >
                      {explanationLoading ? t.explaining : t.explainButton}
                    </button>
                    {explanationError && (
                      <p className="error-message" role="alert">{explanationError}</p>
                    )}
                    {explanation && (
                      <div className="explanation-box">
                        <strong>{t.explanationTitle}</strong>
                        <p>{explanation}</p>
                      </div>
                    )}
                  </div>
                ) : (
                  <p className="explain-help">{t.explainNeedsResults}</p>
                )}
              </section>
            )}
          </section>
        ) : (
          <section className="placeholder-card report-card" aria-labelledby="report-title">
            <span className="section-icon" aria-hidden="true">04</span>
            <p className="eyebrow">{t.reportTitle}</p>
            <h1 id="report-title">{t.reportDescription}</h1>

            {reportReceipt ? (
              <div className="directory-status report-receipt" role="status">
                <strong>{t.reportThanks}</strong>
                <p>
                  {t.reportReference}: <code>{reportReceipt.id}</code>
                </p>
                <p>{t.reportHelp}</p>
                <button
                  type="button"
                  className="example-button"
                  onClick={() => setReportReceipt(null)}
                >
                  {t.reportAnother}
                </button>
              </div>
            ) : (
              <form className="check-form report-form" onSubmit={handleReportSubmit}>
                {(scanResult?.app_name || scanResult?.package_name) && (
                  <button
                    type="button"
                    className="example-button"
                    onClick={handleReportPrefill}
                  >
                    {t.reportPrefill}
                  </button>
                )}
                <label className="field" htmlFor="report-app-name">
                  <span>{t.reportAppName}</span>
                  <input
                    id="report-app-name"
                    className="text-input"
                    name="app_name"
                    type="text"
                    maxLength="150"
                    placeholder={t.reportAppPlaceholder}
                    value={report.app_name}
                    onChange={handleReportChange}
                    required
                  />
                </label>
                <label className="field" htmlFor="report-package-name">
                  <span>{t.reportPackageName}</span>
                  <input
                    id="report-package-name"
                    className="text-input"
                    name="package_name"
                    type="text"
                    maxLength="200"
                    pattern="[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+"
                    placeholder="com.example.app"
                    autoCapitalize="none"
                    spellCheck="false"
                    value={report.package_name}
                    onChange={handleReportChange}
                  />
                </label>
                <label className="field" htmlFor="report-lender-name">
                  <span>{t.reportLenderName}</span>
                  <input
                    id="report-lender-name"
                    className="text-input"
                    name="lender_name"
                    type="text"
                    maxLength="200"
                    value={report.lender_name}
                    onChange={handleReportChange}
                  />
                </label>
                <fieldset className="issue-list">
                  <legend>{t.reportIssuesLegend}</legend>
                  {reportIssueIds.map((issue) => (
                    <label key={issue} className="issue-option">
                      <input
                        type="checkbox"
                        name="issues"
                        value={issue}
                        checked={report.issues.includes(issue)}
                        onChange={handleReportIssue}
                      />
                      <span>{t.reportIssues[issue]}</span>
                    </label>
                  ))}
                </fieldset>
                <label className="field" htmlFor="report-description">
                  <span>{t.reportDetails}</span>
                  <textarea
                    id="report-description"
                    className="text-input text-area"
                    name="description"
                    rows="4"
                    maxLength="1000"
                    aria-describedby="report-description-help"
                    value={report.description}
                    onChange={handleReportChange}
                  />
                  <small id="report-description-help" className="explain-help">
                    {t.reportDetailsHelp}
                  </small>
                </label>
                {reportError && (
                  <p className="error-message" role="alert">{reportError}</p>
                )}
                <button className="primary-button" type="submit" disabled={reportLoading}>
                  {reportLoading ? t.reportSubmitting : t.reportSubmit}
                </button>
              </form>
            )}
            <p className="scan-privacy">{t.reportPrivacy}</p>
          </section>
        )}
      </main>

      <nav className="bottom-nav" aria-label={t.mainNavigation}>
        {navItems.map((item) => (
          <button
            key={item.id}
            type="button"
            className={activeTab === item.id ? 'active' : ''}
            aria-current={activeTab === item.id ? 'page' : undefined}
            onClick={() => setActiveTab(item.id)}
          >
            <span className="nav-icon" aria-hidden="true">{item.icon}</span>
            <span>{t[item.id]}</span>
          </button>
        ))}
      </nav>
    </div>
  )
}

export default App
