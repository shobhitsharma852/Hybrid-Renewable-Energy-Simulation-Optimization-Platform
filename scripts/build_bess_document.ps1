$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$docs = Join-Path $root 'docs'
$utf8 = [Text.UTF8Encoding]::new($false)
$culture = [Globalization.CultureInfo]::InvariantCulture
# Generation date from the clock and revision from the reference document itself,
# so the evidence text and the Word header/footer stay current (they used to be
# fixed at "26 October 2026" and "REV 1.0").
$generatedOn = (Get-Date).ToString('d MMMM yyyy', $culture)
$referenceText = [IO.File]::ReadAllText((Join-Path $docs 'BESS_TECHNICAL_VERIFICATION.md'))
# Named $docRevision because $revision is used further down for the git commit ID.
$docRevision = if ($referenceText -match 'Revision\s+(\d+(?:\.\d+)*)') { $Matches[1] } else { throw 'Revision number not found in BESS_TECHNICAL_VERIFICATION.md' }
function Fmt($value) { return ([double]$value).ToString('0.#########',$culture) }
function Xml([string]$value) { return [Security.SecurityElement]::Escape($value) }
function Defaults([string]$path) {
    $result = [ordered]@{}
    foreach ($line in [IO.File]::ReadAllLines($path)) {
        if ($line -match '^    (\w+):\s*[^=]+?=\s*(.+)$') {
            $key=$Matches[1]; $value=($Matches[2] -split '\s+#',2)[0].Trim()
            if ($value -match 'default_factory=lambda:\s*(\[[^\]]*\])') { $value=$Matches[1] }
            $result[$key]=$value.Trim('"')
        }
    }
    return ,$result
}
function Display($value) {
    if ($null -eq $value) { return 'null' }
    if ($value -is [bool]) { return $value.ToString().ToLowerInvariant() }
    if ($value -is [array]) { return '['+(($value | ForEach-Object { [string]$_ }) -join ', ')+']' }
    return [string]$value
}
$evidence = [Collections.Generic.List[string]]::new()
$evidence.Add('## Appendix A. Project configuration and worked reference design')
$evidence.Add('')
$evidence.Add('These settings were read from saved project configurations on '+$generatedOn+'. They are input snapshots, not newly run results. The compact bank values below use each enabled component''s maximum configured option, which is the single-run fallback selection. They do not identify a previously optimized or saved design.')
$evidence.Add('')
$evidence.Add('| Project | Battery enabled / max option | Nominal bank, kWh | Internal roundtrip, % | Converter max option, kW AC |')
$evidence.Add('|---|---|---:|---:|---:|')
foreach ($dir in (Get-ChildItem (Join-Path $root 'projects') -Directory | Sort-Object Name)) {
    $path=Join-Path $dir.FullName 'components.json'
    if (-not (Test-Path -LiteralPath $path)) { continue }
    $c=ConvertFrom-Json ([IO.File]::ReadAllText($path))
    $qty=0; $conv=0
    if ($c.battery.enabled) { $qty=($c.battery.quantity_options | Measure-Object -Maximum).Maximum }
    if ($c.converter.enabled) { $conv=($c.converter.capacity_kw_options | Measure-Object -Maximum).Maximum }
    $evidence.Add('| '+$dir.Name+' | '+(Display $c.battery.enabled)+' / '+$qty+' | '+(Fmt ($qty*$c.battery.nominal_capacity_kwh_per_string))+' | '+(Fmt $c.battery.roundtrip_efficiency_pct)+' | '+(Fmt $conv)+' |')
}
$evidence.Add('')
$evidence.Add('### A.1 Dhule: full battery and converter settings')
$evidence.Add('')
$evidence.Add('Dhule is used as a concrete reference because the repository already documents that hybrid case. It is not assumed to be the only project of interest. Saved JSON values below override class defaults; an omitted field is explicitly marked inherited. The full method in Sections 1–16 applies to other projects as well.')
$dhulePath=Join-Path $root 'projects/dhule/components.json'
$dhule=ConvertFrom-Json ([IO.File]::ReadAllText($dhulePath))
foreach ($group in @('battery','converter')) {
    $classPath=Join-Path $root ('core/components/'+$group+'.py')
    $defaults=Defaults $classPath
    $evidence.Add('')
    $groupTitle=if ($group -eq 'battery') { 'A.1.1 Battery settings' } else { 'A.1.2 Converter settings' }
    $evidence.Add('### '+$groupTitle)
    $evidence.Add('')
    $evidence.Add('| Field | Value | Source |')
    $evidence.Add('|---|---|---|')
    foreach ($entry in $defaults.GetEnumerator()) {
        $property=$dhule.$group.PSObject.Properties[$entry.Key]
        if ($null -ne $property) { $value=Display $property.Value; $origin='Saved components.json' }
        else { $value=$entry.Value; $origin='Inherited class default' }
        $evidence.Add('| '+$entry.Key+' | '+$value+' | '+$origin+' |')
    }
}
$p=ConvertFrom-Json ([IO.File]::ReadAllText((Join-Path $root 'projects/dhule/project.json')))
$qty=($dhule.battery.quantity_options | Measure-Object -Maximum).Maximum
$conv=($dhule.converter.capacity_kw_options | Measure-Object -Maximum).Maximum
$cap=$qty*$dhule.battery.nominal_capacity_kwh_per_string
$eta=[Math]::Sqrt($dhule.battery.roundtrip_efficiency_pct/100)
$evidence.Add('')
$evidence.Add('### A.2 Dhule fallback-design derivation')
$evidence.Add('')
$evidence.Add('This is an input-derived example, not a simulation or reconstruction of an optimized result. Maximum option selection gives '+$qty+' strings and '+$conv+' kW inverter AC capacity. Nominal energy = '+$qty+' × '+$dhule.battery.nominal_capacity_kwh_per_string+' = '+(Fmt $cap)+' kWh. Initial stored energy = '+(Fmt ($cap*$dhule.battery.initial_state_of_charge_pct/100))+' kWh. Nominal energy above the SOC floor at 100% SOC = '+(Fmt ($cap*(1-$dhule.battery.minimum_state_of_charge_pct/100)))+' kWh. One-way internal efficiency = '+(Fmt $eta)+'.')
$evidence.Add('')
$evidence.Add('Battery charge hardware limit = '+(Fmt ($dhule.battery.nominal_voltage_v*$dhule.battery.max_charge_current_a*$qty/1000))+' kW DC; discharge hardware limit = '+(Fmt ($dhule.battery.nominal_voltage_v*$dhule.battery.max_discharge_current_a*$qty/1000))+' kW DC. The '+$conv+' kW AC inverter is shared with PV, so actual battery AC power may be much lower than the DC current rating. Project timestep = '+$p.simulation_time_step_minutes+' minutes; dispatch = '+$p.dispatch_strategy+'.')
$evidence.Add('')
$evidence.Add('A physical autonomy estimate must also account for actual SOC, accessible capacity, discharge efficiency, load profile and converter headroom. Dividing bank kWh by load kW alone omits these constraints.')

$evidence.Add('')
$evidence.Add('## Appendix B. Source provenance and lookup register')
$evidence.Add('')
$revision = & git -C $root rev-parse HEAD
$evidence.Add('Git HEAD at document generation: '+$revision)
$evidence.Add('')
$evidence.Add('Hashes identify the working-tree files actually inspected. Line references are lookup aids for this snapshot. Local source changes can exist beyond Git HEAD.')
$sources=@('core/components/battery.py','core/components/converter.py','core/components/config.py','core/simulation/battery_soc.py','core/simulation/converter_model.py','core/simulation/dispatch.py','core/simulation/simulator.py','core/simulation/results.py','core/simulation/energy_balance.py','core/simulation/run_project_simulation.py','core/controller/engine.py','core/controller/renewable_first.py','core/optimization/constraints.py','core/optimization/candidate_generator.py','core/optimization/insolare_optimizer.py','core/economics/evaluator.py','projects/dhule/project.json','projects/dhule/components.json')
foreach ($source in $sources) {
    $path=Join-Path $root $source
    $evidence.Add('')
    $evidence.Add('### '+$source)
    $evidence.Add('')
    $evidence.Add('SHA-256: '+(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash)
    foreach ($hit in (Select-String -LiteralPath $path -Pattern '^\s*(class|def)\s+')) {
        $name=$hit.Line.Trim()
        if ($name.Length -gt 115) { $name=$name.Substring(0,115) }
        $evidence.Add('- Line '+$hit.LineNumber+': '+$name)
    }
}

$r=0.05; $N=25
$af=(1-[Math]::Pow(1+$r,-$N))/$r
$repl=80000/[Math]::Pow(1+$r,10)+80000/[Math]::Pow(1+$r,20)
$salv=40000/[Math]::Pow(1+$r,25)
$battNpc=100000+$repl+2000*$af-$salv
# Converter example: 100 kW; 300/kW capital; 250/kW replacement;
# 10/kW/year O&M; 15-year lifetime. Replacement at 15, salvage 5/15 at 25.
$convRepl=25000/[Math]::Pow(1+$r,15)
$convSalv=(25000*5/15)/[Math]::Pow(1+$r,25)
$convNpc=30000+$convRepl+1000*$af-$convSalv
$checks=[ordered]@{
    'B-07: example battery hardware limit, kW' = 500*100*2/1000
    'B-09: stored energy after charge, kWh' = 100+80*0.25*0.9
    'B-11: internal withdrawal, kWh' = 60*0.25/0.9
    'B-13: final SOC after subsequent discharge, %' = 100*(118-60*0.25/0.9)/200
    'C-06: AC discharge energy, kWh' = 60*0.96*0.25
    'D-02: wind AC request for 20 kW DC, kW' = 20/0.95
    'V-03: shared-inverter example mismatch, kW' = (50+30+12.5+10)-(100+2.5)
    'T-01: temperature factor at 0 C' = 0.923
    'T-01: temperature factor at 25 C' = 0.923+0.00345*25-0.0000375*25*25
    'T-01: raw temperature factor at 45 C' = 0.923+0.00345*45-0.0000375*45*45
    'T-03: accessible discharge energy example, kWh' = (100-15.4)-0.2*(200-15.4)
    'A-04: full cycles at 50% DoD' = 750*[Math]::Pow(0.5,-1.3)
    'A-05: one completed half-cycle damage' = 0.5*[Math]::Pow(0.5,1.3)/750
    'A-05: DoD capacity fade increment, percentage points' = 20*0.5*[Math]::Pow(0.5,1.3)/750
    'A-08: one-hour reference calendar fade, points' = 2/8760
    'E-02: 25-year annuity factor at 5%' = $af
    'E-07: battery replacements present value' = $repl
    'E-09: battery salvage present value' = $salv
    'E-10: battery component NPC' = $battNpc
    'E-07: converter replacement present value' = $convRepl
    'E-09: converter salvage present value' = $convSalv
    'E-10: converter component NPC' = $convNpc
    'Battery + shared converter NPC, illustrative subtotal' = $battNpc+$convNpc
}
if ([Math]::Abs($checks['B-09: stored energy after charge, kWh']-118) -gt 1e-9) { throw 'Charge example failed' }
if ([Math]::Abs($checks['V-03: shared-inverter example mismatch, kW']) -gt 1e-9) { throw 'Electrical balance example failed' }
if ([Math]::Abs($checks['T-03: accessible discharge energy example, kWh']-47.68) -gt 1e-9) { throw 'Temperature example failed' }
$evidence.Add('')
$evidence.Add('## Appendix C. Independently recalculated arithmetic and verification status')
$evidence.Add('')
$evidence.Add('The table recalculates the illustrative examples with PowerShell/.NET independently of the engine. The converter economic example uses 100 kW AC, capital 300/kW, replacement 250/kW, annual O&M 10/kW and lifetime 15 years, with N = 25 and r = 5%. It has one replacement at year 15 and 5/15 remaining life at project end. These assumptions are illustrative, not Dhule project values.')
$evidence.Add('')
$evidence.Add('| Check | Recalculated value |')
$evidence.Add('|---|---:|')
foreach ($entry in $checks.GetEnumerator()) { $evidence.Add('| '+$entry.Key+' | '+$entry.Value.ToString('0.000000000000',$culture)+' |') }
$evidence.Add('')
$evidence.Add('Verification status: source logic and configuration fields inspected; example arithmetic recalculated; Word package XML, equation numbering and field coverage checked by the document builder. Engine tests, a new project simulation and a fresh HOMER benchmark were not run for this documentation task. No rendered page-by-page visual inspection was performed. Existing engine code and saved project outputs were not modified.')
[IO.File]::WriteAllLines((Join-Path $docs 'BESS_VERIFICATION_EVIDENCE.md'),$evidence,$utf8)

# Build a self-contained .docx with native editable Office Math equations.
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Paragraph([string]$text,[string]$style='Normal') {
    return '<w:p><w:pPr><w:pStyle w:val="'+$style+'"/></w:pPr><w:r><w:t xml:space="preserve">'+(Xml $text)+'</w:t></w:r></w:p>'
}
function PlainMath([string]$text) { return '<m:r><m:rPr><m:sty m:val="p"/></m:rPr><m:t xml:space="preserve">'+(Xml $text)+'</m:t></m:r>' }
function MathRun([string]$text) {
    # Convert Unicode index notation into genuine editable Office Math scripts.
    if ($text -match '^(.+)\^\((.+)\)$') {
        $powerBase=$Matches[1]; $powerExponent=$Matches[2]
        return '<m:sSup><m:e>'+(MathRun $powerBase)+'</m:e><m:sup>'+(MathRun $powerExponent)+'</m:sup></m:sSup>'
    }
    $indexMap=@{'₀'='0';'₁'='1';'₂'='2';'₃'='3';'₄'='4';'₅'='5';'₆'='6';'₇'='7';'₈'='8';'₉'='9';'ₛ'='s';'ₜ'='t';'ₘ'='m';'ᵢ'='i';'ₙ'='n';'ᵣ'='r';'ᵈ'='d';'꜀'='c'}
    $supMap=@{'²'='2';'ᴺ'='N';'⁻'='−';'ᵇ'='b';'ᴰ'='D';'ᴬ'='A';'ᶜ'='C';'ᵏ'='k'}
    $out=[Text.StringBuilder]::new(); $offset=0
    foreach ($hit in [regex]::Matches($text,'(\([^()]+\)|[A-Za-zΑ-Ωα-ω])([₀₁₂₃₄₅₆₇₈₉ₛₜₘᵢₙᵣᵈ꜀]+|[²ᴺ⁻ᵇᴰᴬᶜᵏ]+)')) {
        if ($hit.Index -gt $offset) { [void]$out.Append((PlainMath $text.Substring($offset,$hit.Index-$offset))) }
        $suffix=$hit.Groups[2].Value
        $isSub=$indexMap.ContainsKey([string]$suffix[0]); $value=''
        foreach ($char in $suffix.ToCharArray()) {
            if ($isSub) { $value+=$indexMap[[string]$char] } else { $value+=$supMap[[string]$char] }
        }
        $tag=if ($isSub) { 'sSub' } else { 'sSup' }
        $slot=if ($isSub) { 'sub' } else { 'sup' }
        [void]$out.Append('<m:'+$tag+'><m:e>'+(PlainMath $hit.Groups[1].Value)+'</m:e><m:'+$slot+'>'+(PlainMath $value)+'</m:'+$slot+'></m:'+$tag+'>')
        $offset=$hit.Index+$hit.Length
    }
    if ($offset -lt $text.Length) { [void]$out.Append((PlainMath $text.Substring($offset))) }
    return $out.ToString()
}
function Equation([string]$line) {
    if ($line -notmatch '^\[([A-Z]-\d+)\]\s*(.*)$') { throw 'Malformed equation: '+$line }
    $label=$Matches[1]; $formula=$Matches[2]
    $xml=[Text.StringBuilder]::new()
    [void]$xml.Append('<w:p><w:pPr><w:pStyle w:val="Equation"/></w:pPr><m:oMathPara><m:oMathParaPr><m:jc m:val="left"/></m:oMathParaPr><m:oMath>')
    $offset=0
    foreach ($fraction in [regex]::Matches($formula,'«([^«»¦]+)¦([^«»¦]+)»')) {
        if ($fraction.Index -gt $offset) { [void]$xml.Append((MathRun $formula.Substring($offset,$fraction.Index-$offset))) }
        [void]$xml.Append('<m:f><m:fPr><m:type m:val="bar"/></m:fPr><m:num>'+(MathRun $fraction.Groups[1].Value)+'</m:num><m:den>'+(MathRun $fraction.Groups[2].Value)+'</m:den></m:f>')
        $offset=$fraction.Index+$fraction.Length
    }
    if ($offset -lt $formula.Length) { [void]$xml.Append((MathRun $formula.Substring($offset))) }
    [void]$xml.Append((MathRun ('    ('+$label+')')))
    [void]$xml.Append('</m:oMath></m:oMathPara></w:p>')
    return $xml.ToString()
}
$text=[IO.File]::ReadAllText((Join-Path $docs 'BESS_TECHNICAL_VERIFICATION.md'))
$allText=$text+"`n"+($evidence -join "`n")
$equations=[regex]::Matches($text,'(?m)^\[([A-Z]-\d+)\]')
if (($equations | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique).Count -ne $equations.Count) { throw 'Duplicate equation numbers' }
# Each configured field must be explained in the body, not only in input snapshots.
foreach ($group in @('battery','converter')) {
    $fields=Defaults (Join-Path $root ('core/components/'+$group+'.py'))
    foreach ($field in $fields.Keys) { if (-not $text.Contains($field)) { throw 'Missing configuration field in reference: '+$field } }
}
$body=[Text.StringBuilder]::new()
$table=$false; $firstRow=$false
foreach ($line in ($allText -split '\r?\n')) {
    if ($line.StartsWith('|')) {
        if ($line -match '^\|[\s:|\-]+\|$') { continue }
        if (-not $table) {
            [void]$body.Append('<w:tbl><w:tblPr><w:tblW w:w="9900" w:type="dxa"/><w:tblBorders><w:top w:val="single" w:sz="4" w:color="7990A8"/><w:bottom w:val="single" w:sz="4" w:color="7990A8"/><w:left w:val="single" w:sz="4" w:color="7990A8"/><w:right w:val="single" w:sz="4" w:color="7990A8"/><w:insideH w:val="single" w:sz="4" w:color="BFCBD6"/><w:insideV w:val="single" w:sz="4" w:color="BFCBD6"/></w:tblBorders><w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr>')
            $table=$true; $firstRow=$true
        }
        $cells=$line.Trim('|').Split('|')
        [void]$body.Append('<w:tr><w:trPr><w:cantSplit/>'+$(if ($firstRow) { '<w:tblHeader/>' } else { '' })+'</w:trPr>')
        foreach ($cell in $cells) {
            $shade=if ($firstRow) { '<w:shd w:fill="DCE6F1"/>' } else { '' }
            $style=if ($firstRow) { 'TableHeader' } else { 'TableText' }
            [void]$body.Append('<w:tc><w:tcPr><w:tcW w:w="'+[int](9900/$cells.Count)+'" w:type="dxa"/>'+$shade+'</w:tcPr>'+(Paragraph $cell.Trim() $style)+'</w:tc>')
        }
        [void]$body.Append('</w:tr>'); $firstRow=$false
        continue
    }
    if ($table) { [void]$body.Append('</w:tbl>'); $table=$false }
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    if ($line -match '^\[[A-Z]-\d+\]') { [void]$body.Append((Equation $line)); continue }
    $style='Normal'; $value=$line
    if ($line.StartsWith('### ')) { $style='Heading2'; $value=$line.Substring(4) }
    elseif ($line.StartsWith('## ')) { $style='Heading1'; $value=$line.Substring(3) }
    elseif ($line.StartsWith('# ')) { $style='Title'; $value=$line.Substring(2) }
    [void]$body.Append((Paragraph $value $style))
}
if ($table) { [void]$body.Append('</w:tbl>') }
$ns='xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
$document='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document '+$ns+'><w:body>'+$body.ToString()+'<w:sectPr><w:headerReference w:type="default" r:id="rId2"/><w:footerReference w:type="default" r:id="rId3"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1000" w:right="950" w:bottom="1000" w:left="1050" w:header="450" w:footer="450"/></w:sectPr></w:body></w:document>'
if ($document -match '[«»¦]') { throw 'Unconverted equation syntax in document XML' }
$styles='<?xml version="1.0" encoding="UTF-8"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="21"/><w:lang w:val="en-IN"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="110" w:line="265" w:lineRule="auto"/><w:widowControl/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:pPr><w:keepNext/><w:spacing w:before="380" w:after="240"/></w:pPr><w:rPr><w:b/><w:color w:val="183A61"/><w:sz w:val="44"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:pPr><w:keepNext/><w:pageBreakBefore/><w:spacing w:before="100" w:after="220"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:color w:val="183A61"/><w:sz w:val="30"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:keepNext/><w:spacing w:before="200" w:after="110"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:color w:val="24527D"/><w:sz w:val="24"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Equation"><w:name w:val="Equation"/><w:pPr><w:keepNext/><w:ind w:left="120"/><w:spacing w:before="130" w:after="160"/></w:pPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="22"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:pPr><w:spacing w:after="35" w:line="235" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="18"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="TableHeader"><w:name w:val="Table Header"/><w:basedOn w:val="TableText"/><w:rPr><w:b/><w:sz w:val="18"/><w:color w:val="183A61"/></w:rPr></w:style></w:styles>'
$contentTypes='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>'
$entries=@{
    '[Content_Types].xml'=$contentTypes
    '_rels/.rels'='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    'word/document.xml'=$document
    'word/styles.xml'=$styles
    'word/_rels/document.xml.rels'='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>'
    'word/header1.xml'='<?xml version="1.0" encoding="UTF-8"?><w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:color w:val="8493A1"/><w:sz w:val="16"/></w:rPr><w:t>HYBRID ENGINE | BESS TECHNICAL VERIFICATION | REV '+$docRevision+'</w:t></w:r></w:p></w:hdr>'
    'word/footer1.xml'='<?xml version="1.0" encoding="UTF-8"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:color w:val="8493A1"/><w:sz w:val="16"/></w:rPr><w:t>'+$generatedOn+' | Implementation reference | Page </w:t></w:r><w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'
}
$output=Join-Path $docs 'BESS_Technical_Verification.docx'
$stream=[IO.File]::Open($output,[IO.FileMode]::Create)
$zip=[IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($entry in $entries.GetEnumerator()) {
        [void][xml]$entry.Value
        $writer=[IO.StreamWriter]::new($zip.CreateEntry($entry.Key).Open(),$utf8)
        try { $writer.Write($entry.Value) } finally { $writer.Dispose() }
    }
} finally { $zip.Dispose(); $stream.Dispose() }
$read=[IO.Compression.ZipFile]::OpenRead($output)
try {
    foreach ($part in $read.Entries) {
        $reader=[IO.StreamReader]::new($part.Open())
        try { [void][xml]$reader.ReadToEnd() } finally { $reader.Dispose() }
    }
    $equationCount=([regex]::Matches($document,'<m:oMath>')).Count
    $fractionCount=([regex]::Matches($document,'<m:f>')).Count
    if ($equationCount -ne $equations.Count) { throw 'Equation count mismatch' }
    Write-Output ('Verified '+$read.Entries.Count+' XML parts; '+$equationCount+' uniquely numbered editable equations; '+$fractionCount+' native fractions; battery/converter configuration field coverage complete.')
} finally { $read.Dispose() }
Write-Output ('Created '+$output)
Write-Output ('DoD cycles: '+$checks['A-04: full cycles at 50% DoD'])
Write-Output ('DoD half-cycle damage: '+$checks['A-05: one completed half-cycle damage'])
Write-Output ('Battery component NPC: '+$battNpc)
Write-Output ('Converter component NPC: '+$convNpc)
