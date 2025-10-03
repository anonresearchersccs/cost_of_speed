# 📋 Submission Checklist for Economic Geography

**Paper**: The Cost of Speed: Latency Effects in High-Speed Rail Networks  
**Authors**: Federico Pablo-Martí, Leopoldo Albarrán, Juan Luis Santos  
**Target Journal**: *Economic Geography*  
**Date**: October 2, 2025

---

## 🎯 PRE-SUBMISSION CHECKLIST

Use this checklist to ensure everything is ready before submitting to *Economic Geography*.

---

## ✅ PHASE 1: CODE AND ANALYSIS

### Execution
- [ ] **Notebook runs without errors in full mode**
  - [ ] Set `CONFIG = AnalysisConfig(mode='full')` in Cell 1
  - [ ] Kernel → Restart & Clear Output
  - [ ] Kernel → Restart & Run All
  - [ ] Execution completes (~20-30 minutes)
  - [ ] No error messages

### Outputs Generated
- [ ] **All 7 figures generated** (`Output/figures/`)
  - [ ] Figure_1_Network_Map.pdf + .png
  - [ ] Figure_2_Service_Distribution.pdf + .png
  - [ ] Figure_3_Accessibility_Changes.pdf + .png
  - [ ] Figure_4_Inequality_Analysis.pdf + .png
  - [ ] Figure_5_Spatial_Patterns.pdf + .png
  - [ ] Figure_6_DID_Results.pdf + .png
  - [ ] Figure_7_Counterfactual_Comparison.pdf + .png

- [ ] **All 3 tables generated** (`Output/tables/`)
  - [ ] Table_1_Descriptive_Statistics.tex
  - [ ] Table_2_City_Size_Analysis.tex
  - [ ] Table_3_DID_Results.tex

- [ ] **All metrics files generated** (`Output/metrics/`)
  - [ ] metrics_comparison.csv
  - [ ] station_level_results.csv
  - [ ] by_city_size.csv (if computed)

### Quality Checks
- [ ] **Figures are publication-quality**
  - [ ] PDF versions are vector (not pixelated)
  - [ ] PNG versions are 300 DPI
  - [ ] All labels are readable
  - [ ] No overlapping text
  - [ ] Color schemes are colorblind-friendly
  - [ ] Legends are clear and complete

- [ ] **Tables compile in LaTeX**
  - [ ] All .tex files compile without errors
  - [ ] Formatting is correct
  - [ ] Numbers are properly aligned
  - [ ] All rows and columns are present

- [ ] **Results are reasonable**
  - [ ] No infinite or NaN values
  - [ ] Values are in expected ranges
  - [ ] Trends make sense
  - [ ] No obvious errors

---

## ✅ PHASE 2: DOCUMENTATION

### Essential Documentation
- [ ] **README.md is complete**
  - [ ] Overview clear and concise
  - [ ] Installation instructions tested
  - [ ] Quick start guide works
  - [ ] All sections filled out
  - [ ] Contact information updated

- [ ] **DATA_DICTIONARY.md is complete**
  - [ ] All variables defined
  - [ ] Units specified
  - [ ] Ranges documented
  - [ ] Missing data addressed

- [ ] **DATA_PROVENANCE.md is complete**
  - [ ] All sources documented
  - [ ] Licenses specified
  - [ ] Access methods described
  - [ ] Processing steps documented

- [ ] **CODE_AVAILABILITY_STATEMENT.md is ready**
  - [ ] Repository URL updated
  - [ ] DOI placeholder ready
  - [ ] Contact information current
  - [ ] License clear

### Environment Specifications
- [ ] **environment.yml is accurate**
  - [ ] All packages listed
  - [ ] Versions are exact
  - [ ] Can create environment successfully
  - [ ] Tested on clean system

- [ ] **requirements_sota.txt is accurate**
  - [ ] All pip packages listed
  - [ ] Versions match environment.yml
  - [ ] Installation works

---

## ✅ PHASE 3: PAPER MANUSCRIPT

### Content Alignment
- [ ] **Every number in paper has source in code**
  - [ ] Abstract: All statistics traceable
  - [ ] Introduction: All cited numbers correct
  - [ ] Results: All values match outputs
  - [ ] Discussion: All interpretations justified

- [ ] **Figures in paper match outputs**
  - [ ] Figure 1 = Output/figures/Figure_1_...
  - [ ] Figure 2 = Output/figures/Figure_2_...
  - [ ] (Continue for all figures)

- [ ] **Tables in paper match outputs**
  - [ ] Table 1 = Output/tables/Table_1_...
  - [ ] (Continue for all tables)

### Methods Section
- [ ] **Methods describe actual implementation**
  - [ ] All formulas match code
  - [ ] All parameters documented
  - [ ] Temporal resolution stated (288 slots)
  - [ ] Software versions mentioned

- [ ] **Limitations section included**
  - [ ] Data limitations acknowledged
  - [ ] Methodological assumptions stated
  - [ ] Simplifications justified

### Code Availability Statement
- [ ] **Included in paper**
  - [ ] In Methods or Data Availability section
  - [ ] Repository URL provided
  - [ ] License mentioned
  - [ ] Data access explained

---

## ✅ PHASE 4: SUPPLEMENTARY MATERIALS

### Organization
- [ ] **Supplementary folder organized**
  - [ ] All files named clearly
  - [ ] Structure matches paper references
  - [ ] README included

### Content (if SOTA integrated)
- [ ] **Section S1: Methodology** 
  - [ ] Accessibility index formulas
  - [ ] Parameter justifications
  - [ ] Computational details

- [ ] **Section S2: Latency Analysis**
  - [ ] Complete formulation
  - [ ] Statistical tests
  - [ ] Additional figures

- [ ] **Section S3: Sensitivity Analysis**
  - [ ] Parameter ranges
  - [ ] Tornado diagram
  - [ ] Robustness conclusions

- [ ] **Section S4: Station-Level Results**
  - [ ] Complete table
  - [ ] Summary statistics

- [ ] **Section S5: Code Availability**
  - [ ] Repository information
  - [ ] Reproduction instructions

### Quality
- [ ] **All supplementary figures are high-quality**
  - [ ] Resolution adequate (300 DPI)
  - [ ] Labels readable
  - [ ] Formatting consistent

- [ ] **All supplementary tables are formatted**
  - [ ] LaTeX compiles
  - [ ] Alignment correct
  - [ ] Captions complete

---

## ✅ PHASE 5: REPOSITORY

### GitHub Repository
- [ ] **Repository is public** (or ready to be made public)
- [ ] **Repository is organized**
  - [ ] No unnecessary files
  - [ ] .gitignore configured
  - [ ] No large binary files (>100 MB)
  - [ ] No sensitive information

- [ ] **README in repository is comprehensive**
  - [ ] Installation works from scratch
  - [ ] Quick start tested
  - [ ] All links work
  - [ ] Contact info updated

- [ ] **License file present**
  - [ ] LICENSE file in root
  - [ ] MIT License text complete
  - [ ] Copyright year and authors correct

### Documentation Files
- [ ] **All .md files present**
  - [ ] README.md
  - [ ] DATA_DICTIONARY.md
  - [ ] DATA_PROVENANCE.md
  - [ ] CODE_AVAILABILITY_STATEMENT.md
  - [ ] QUICKSTART.md
  - [ ] PROJECT_OVERVIEW.md

- [ ] **All documentation is up-to-date**
  - [ ] Dates current
  - [ ] No "TODO" or "TBD" placeholders
  - [ ] All links functional
  - [ ] No broken references

---

## ✅ PHASE 6: REPRODUCIBILITY

### Independent Test
- [ ] **Tested on clean system**
  - [ ] Created fresh environment
  - [ ] Installed from environment.yml
  - [ ] Ran notebook without errors
  - [ ] Outputs match expected

### Verification
- [ ] **Results are reproducible**
  - [ ] Run 1 outputs saved
  - [ ] Run 2 completed
  - [ ] Compared outputs
  - [ ] Differences < 0.1% (numerical tolerance)

### Time Estimates
- [ ] **Execution time documented**
  - [ ] Test mode: ~3-5 minutes
  - [ ] Full mode: ~20-30 minutes (12 cores)
  - [ ] Full mode: ~45-60 minutes (4 cores)

---

## ✅ PHASE 7: FINAL CHECKS

### Paper Quality
- [ ] **Abstract is clear and accurate**
  - [ ] All numbers correct
  - [ ] Main findings stated
  - [ ] Contribution clear

- [ ] **Introduction sets up the paper well**
  - [ ] Research question clear
  - [ ] Gap identified
  - [ ] Contribution stated

- [ ] **Results are well-presented**
  - [ ] Figures support claims
  - [ ] Tables are informative
  - [ ] Text explains findings

- [ ] **Discussion addresses limitations**
  - [ ] Methodological limitations acknowledged
  - [ ] Data limitations discussed
  - [ ] Future work suggested

### Formatting
- [ ] **Paper follows journal style**
  - [ ] Word limit respected
  - [ ] Citation style correct
  - [ ] Figure/table format correct
  - [ ] Keywords included

- [ ] **Figures meet specifications**
  - [ ] Format: PDF or high-res PNG
  - [ ] Color: RGB (not CMYK)
  - [ ] Resolution: 300 DPI minimum
  - [ ] File size: < 10 MB each

### References
- [ ] **All code/data sources cited**
  - [ ] IGN cited for station data
  - [ ] INE cited for population
  - [ ] RENFE acknowledged
  - [ ] Software packages cited (key ones)

- [ ] **All methodological references included**
  - [ ] Temporal networks: Holme & Saramäki
  - [ ] Accessibility: Hansen, Kwan, etc.
  - [ ] Parameters: Justification sources

---

## ✅ PHASE 8: SUBMISSION MATERIALS

### Journal Submission Portal
- [ ] **Account created** on Economic Geography portal
- [ ] **All author information** entered
  - [ ] Names
  - [ ] Affiliations
  - [ ] ORCID IDs
  - [ ] Email addresses

### Files to Upload
- [ ] **Main manuscript**
  - [ ] Title page (separate file)
  - [ ] Abstract
  - [ ] Main text
  - [ ] References
  - [ ] Figure captions
  - [ ] Table captions

- [ ] **Figures** (separate files)
  - [ ] Figure 1
  - [ ] Figure 2
  - [ ] ... (all 7)

- [ ] **Tables** (separate files or embedded)
  - [ ] Table 1
  - [ ] Table 2
  - [ ] Table 3

- [ ] **Supplementary materials**
  - [ ] Supplementary_Materials.pdf
  - [ ] All supplementary figures
  - [ ] All supplementary tables

### Cover Letter
- [ ] **Cover letter written**
  - [ ] Addressed to editor
  - [ ] Summarizes contribution
  - [ ] Explains fit with journal
  - [ ] States data/code availability
  - [ ] Lists suggested reviewers (optional)
  - [ ] States no conflicts of interest

### Supplementary Information for Editor
- [ ] **Data availability statement**
  - [ ] Where data can be accessed
  - [ ] What data is public
  - [ ] What data requires request

- [ ] **Code availability statement**
  - [ ] GitHub repository URL
  - [ ] License information
  - [ ] Reproduction instructions

- [ ] **Competing interests statement**
  - [ ] None (or specify)

- [ ] **Author contributions statement**
  - [ ] Who did what
  - [ ] CRediT taxonomy

- [ ] **Funding statement**
  - [ ] Funding sources
  - [ ] Grant numbers
  - [ ] Acknowledgments

---

## ✅ FINAL VERIFICATION

### Last-Minute Checks
- [ ] **Paper spell-checked**
- [ ] **All author names correct**
- [ ] **Affiliations current**
- [ ] **Email addresses valid**
- [ ] **File names follow journal requirements**
- [ ] **All files upload successfully**
- [ ] **Confirmation email received**

### Backup
- [ ] **All materials backed up**
  - [ ] Local backup
  - [ ] Cloud backup
  - [ ] Version controlled (Git)

### Communication
- [ ] **Coauthors informed** of submission
- [ ] **Coauthors approved** final version
- [ ] **All coauthors agreed** to submission

---

## 🎉 SUBMISSION COMPLETE!

Once all items are checked:

1. **Submit manuscript** via journal portal
2. **Save confirmation** email
3. **Note submission date** and reference number
4. **Update repository** (if needed)
5. **Archive submission version** (Git tag)

### Expected Timeline

- **Submission**: Day 0
- **Editorial review**: 1-2 weeks
- **Peer review**: 6-12 weeks
- **Revisions**: 2-4 weeks
- **Final decision**: 10-16 weeks total

---

## 📞 Need Help?

**Technical issues**:
- GitHub repository issues
- Code execution problems
- Contact: federico.pablo@uah.es

**Journal submission**:
- *Economic Geography* editorial office
- Portal: [journal website]

---

## 🌟 Good Luck!

You've done excellent work. This paper will make a significant contribution to the field.

**Key Strengths**:
- ✅ Innovative methodology (temporal networks + latency)
- ✅ Rigorous implementation
- ✅ High reproducibility
- ✅ Policy relevance
- ✅ Open science practices

**This is publication-ready work. Trust your preparation!**

---

*Checklist Version 1.0*  
*Last Updated: October 2, 2025*  
*For: Economic Geography submission*

**After submission**: Save this checklist with your submission materials for future reference.

