$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$docs = Join-Path $root 'docs'
$utf8 = New-Object System.Text.UTF8Encoding($false)
# Generation date is taken from the clock (it used to be fixed at 22 October 2026,
# which mislabelled every later rebuild).
$generatedOn = (Get-Date).ToString('d MMMM yyyy', [Globalization.CultureInfo]::InvariantCulture)
$evidence = [System.Collections.Generic.List[string]]::new()
$evidence.Add('# Calculation inspection evidence')
$evidence.Add('')
$evidence.Add('Generated: ' + $generatedOn + ' (first issued 22 October 2026). This appendix records source provenance, independent worked-example arithmetic and available saved-output inventory. It does not itself run the engine or a HOMER comparison.')
$evidence.Add('')
$commit = & git -C $root rev-parse HEAD
$evidence.Add('Git HEAD: ' + $commit)
$evidence.Add('')
# The original text here said the project Python could not start and no tests
# were run; that described the 22 October inspection only and is no longer true.
$evidence.Add('Scope: this file is generated from the current source code and project files. Worked-example arithmetic below is recalculated independently with PowerShell/.NET. Engine test results and the HOMER Pro comparison are recorded in docs/VALIDATION.md and docs/CHANGELOG.md.')
$evidence.Add('')
$r = 0.05
$n = 20
$crf = $r * [Math]::Pow(1+$r,$n) / ([Math]::Pow(1+$r,$n)-1)
$af = 1/$crf
$replacement = 200000/[Math]::Pow(1+$r,12)
$salvage = 200000*(4.0/12)/[Math]::Pow(1+$r,20)
$npc = 1000000+$replacement-$salvage+880000*$af
$annual = $npc*$crf
$tc = (30+25*(1-(0.2/0.9)+25*(0.2/0.9)*(-0.004)))/(1+25*(0.2/0.9)*(-0.004))
$checks = [ordered]@{
    'PV cell temperature, C' = $tc
    'PV DC output, kW' = 1000*0.9*0.8*(1-0.004*($tc-25))
    'Wind net output, kW' = 2*350*0.9*0.9
    'Battery SOC after charge, percent' = 100*(100+80*0.25*0.9)/200
    'Battery SOC after discharge, percent' = 100*(118-60*0.25/0.9)/200
    'Dispatch balance mismatch, kW' = (50+30+22/0.96)-(100+(50+22/0.96)*0.04)
    'CRF' = $crf
    'Annuity factor' = $af
    'Replacement present value' = $replacement
    'Salvage present value' = $salvage
    'Net present cost' = $npc
    'Annualized total' = $annual
    'LCOE' = $annual/320000
}
$evidence.Add('## Independently recalculated examples')
$evidence.Add('')
$evidence.Add('| Quantity | Recalculated value |')
$evidence.Add('|---|---:|')
foreach ($entry in $checks.GetEnumerator()) { $evidence.Add('| '+$entry.Key+' | '+$entry.Value.ToString('F9',[Globalization.CultureInfo]::InvariantCulture)+' |') }
if ([Math]::Abs($tc-50) -gt 1e-9 -or [Math]::Abs($checks['Dispatch balance mismatch, kW']) -gt 1e-9) { throw 'Worked-example reconciliation failed' }
$evidence.Add('')
$evidence.Add('## Source hashes and function locations')
$evidence.Add('')
$evidence.Add('SHA-256 hashes identify the inspected working-tree files, including the separate wind v2 implementation. Function line numbers refer to this snapshot.')
$files = @(Get-ChildItem (Join-Path $root 'core') -Recurse -Filter '*.py' | Where-Object { $_.Length -gt 0 } | Sort-Object FullName)
foreach ($file in $files) {
    $relative = $file.FullName.Substring($root.Length+1).Replace('\','/')
    $evidence.Add('')
    $evidence.Add('### '+$relative)
    $evidence.Add('')
    $evidence.Add('SHA-256: '+(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash)
    $evidence.Add('')
    foreach ($hit in (Select-String -LiteralPath $file.FullName -Pattern '^\s*(def|class)\s+')) { $evidence.Add('- Line '+$hit.LineNumber+': '+$hit.Line.Trim()) }
}
$evidence.Add('')
$evidence.Add('## Saved project outputs available for a case-specific review')
$evidence.Add('')
$evidence.Add('These files are existing artifacts; their presence does not establish freshness or correspondence to current inputs. No existing outputs were modified. JSON summaries are reproduced below for traceability, with no claim that they were regenerated.')
foreach ($project in (Get-ChildItem (Join-Path $root 'projects') -Directory | Sort-Object Name)) {
    $evidence.Add('')
    $evidence.Add('### '+$project.Name)
    foreach ($configName in @('project.json','components.json','load_generation.json')) {
        $configPath = Join-Path $project.FullName $configName
        if (Test-Path -LiteralPath $configPath) {
            $evidence.Add('')
            $evidence.Add('Configuration snapshot: '+$configName+'; SHA-256 '+(Get-FileHash -LiteralPath $configPath -Algorithm SHA256).Hash)
            $evidence.Add('')
            $evidence.Add('```json')
            $evidence.Add([IO.File]::ReadAllText($configPath))
            $evidence.Add('```')
        }
    }
    foreach ($inputName in @('load.csv','resources.csv')) {
        $inputPath = Join-Path (Join-Path $project.FullName 'inputs') $inputName
        if (Test-Path -LiteralPath $inputPath) { $evidence.Add('- Input '+$inputName+'; SHA-256 '+(Get-FileHash -LiteralPath $inputPath -Algorithm SHA256).Hash) }
    }
    $outputs = Join-Path $project.FullName 'outputs'
    if (Test-Path -LiteralPath $outputs) {
        foreach ($item in (Get-ChildItem -LiteralPath $outputs -File | Sort-Object Name)) {
            $evidence.Add('- '+$item.Name+'; '+$item.Length+' bytes; SHA-256 '+(Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash)
        }
        foreach ($summaryName in @('simulation_summary.json','results_economics.json','optimization_meta.json','insolare_optimization_meta.json')) {
        $summary = Join-Path $outputs $summaryName
        if (Test-Path -LiteralPath $summary) {
            $evidence.Add('')
            $evidence.Add('Saved output: '+$summaryName)
            $evidence.Add('')
            $evidence.Add('```json')
            $evidence.Add([IO.File]::ReadAllText($summary))
            $evidence.Add('```')
        }
        }
    } else { $evidence.Add('No outputs directory present.') }
}
[IO.File]::WriteAllLines((Join-Path $docs 'CALCULATION_EVIDENCE.md'),$evidence,$utf8)

# Build an editable Office Open XML document without third-party dependencies.
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Escape-Xml([string]$value) { return [System.Security.SecurityElement]::Escape($value) }
function Paragraph-Xml([string]$value,[string]$style = 'Normal') {
    $value = $value.Replace('**','').Replace('`','')
    return '<w:p><w:pPr><w:pStyle w:val="'+$style+'"/></w:pPr><w:r><w:t xml:space="preserve">'+(Escape-Xml $value)+'</w:t></w:r></w:p>'
}
$body = [Text.StringBuilder]::new()
$insideCode = $false
$tableOpen = $false
$allLines = @([IO.File]::ReadAllLines((Join-Path $docs 'CALCULATION_REFERENCE.md')))+@('','# Appendix A. Source and calculation evidence','')+@($evidence | Select-Object -Skip 1)
foreach ($line in $allLines) {
    if ($line.StartsWith('|')) {
        if ($line -match '^\|[\s:|\-]+\|$') { continue }
        if (-not $tableOpen) {
            [void]$body.Append('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders><w:top w:val="single" w:sz="4" w:color="CCD5DF"/><w:left w:val="single" w:sz="4" w:color="CCD5DF"/><w:bottom w:val="single" w:sz="4" w:color="CCD5DF"/><w:right w:val="single" w:sz="4" w:color="CCD5DF"/><w:insideH w:val="single" w:sz="4" w:color="CCD5DF"/><w:insideV w:val="single" w:sz="4" w:color="CCD5DF"/></w:tblBorders></w:tblPr>')
            $tableOpen = $true
        }
        [void]$body.Append('<w:tr>')
        foreach ($cell in $line.Trim('|').Split('|')) { [void]$body.Append('<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>'+(Paragraph-Xml $cell.Trim() 'TableText')+'</w:tc>') }
        [void]$body.Append('</w:tr>')
        continue
    }
    if ($tableOpen) { [void]$body.Append('</w:tbl>'); $tableOpen = $false }
    if ($line.StartsWith('```')) { $insideCode = -not $insideCode; continue }
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    $style = 'Normal'
    $value = $line
    if ($line.StartsWith('### ')) { $style='Heading2'; $value=$line.Substring(4) }
    elseif ($line.StartsWith('## ')) { $style='Heading1'; $value=$line.Substring(3) }
    elseif ($line.StartsWith('# ')) { $style='Title'; $value=$line.Substring(2) }
    elseif ($line -match '^\[[A-Z]') { $style='Equation' }
    elseif ($insideCode) { $style='Code' }
    [void]$body.Append((Paragraph-Xml $value $style))
}
if ($tableOpen) { [void]$body.Append('</w:tbl>') }
$document = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+$body.ToString()+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1080" w:right="1000" w:bottom="1080" w:left="1000"/><w:footerReference w:type="default" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId2"/></w:sectPr></w:body></w:document>'
$styles = '<?xml version="1.0" encoding="UTF-8"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="140"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="240"/></w:pPr><w:rPr><w:b/><w:color w:val="17365D"/><w:sz w:val="40"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:pPr><w:keepNext/><w:outlineLvl w:val="0"/><w:spacing w:before="260" w:after="160"/></w:pPr><w:rPr><w:b/><w:color w:val="17365D"/><w:sz w:val="30"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:pPr><w:keepNext/><w:outlineLvl w:val="1"/><w:spacing w:before="200" w:after="120"/></w:pPr><w:rPr><w:b/><w:color w:val="244A73"/><w:sz w:val="25"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Equation"><w:name w:val="Equation"/><w:pPr><w:ind w:left="180"/><w:spacing w:before="100" w:after="160"/></w:pPr><w:rPr><w:rFonts w:ascii="Cambria" w:hAnsi="Cambria"/><w:color w:val="17365D"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:pPr><w:spacing w:after="80"/></w:pPr><w:rPr><w:sz w:val="19"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="17"/></w:rPr></w:style></w:styles>'
$footerRef = '<w:footerReference w:type="default" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId2"/>'
$document = $document.Replace($footerRef,'').Replace('<w:sectPr>','<w:sectPr>'+$footerRef)
$entries = @{
    '[Content_Types].xml' = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>'
    '_rels/.rels' = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    'word/document.xml' = $document
    'word/styles.xml' = $styles
    'word/_rels/document.xml.rels' = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>'
    'word/footer1.xml' = '<?xml version="1.0" encoding="UTF-8"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:t>Hybrid Engine | Calculation Reference | Page </w:t></w:r><w:fldSimple w:instr="PAGE"/></w:p></w:ftr>'
}
$outputPath = Join-Path $docs 'Hybrid_Engine_Calculation_Reference.docx'
$stream = [IO.File]::Open($outputPath,[IO.FileMode]::Create)
$archive = [IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($entry in $entries.GetEnumerator()) {
        [void][xml]$entry.Value
        $part = $archive.CreateEntry($entry.Key)
        $writer = [IO.StreamWriter]::new($part.Open(),$utf8)
        try { $writer.Write($entry.Value) } finally { $writer.Dispose() }
    }
} finally { $archive.Dispose(); $stream.Dispose() }
$read = [IO.Compression.ZipFile]::OpenRead($outputPath)
try {
    foreach ($part in $read.Entries) {
        $reader = [IO.StreamReader]::new($part.Open())
        try { [void][xml]$reader.ReadToEnd() } finally { $reader.Dispose() }
    }
    Write-Output ('DOCX verification: '+$read.Entries.Count+' XML parts parsed successfully.')
} finally { $read.Dispose() }
Write-Output ('Created: '+$outputPath)
foreach ($entry in $checks.GetEnumerator()) { Write-Output ($entry.Key+': '+$entry.Value) }
