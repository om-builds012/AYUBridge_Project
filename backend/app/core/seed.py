import json
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.models import (
    AuditLog,
    MappingRelationship,
    MappingSource,
    SearchHistory,
    TerminologyRecord,
    TerminologySystem,
    User,
)


ILLUSTRATIVE_NAMASTE_RECORDS = [
    {
        "terminology_code": "DEMO-NAM-AYU-001",
        "medical_term": "Jwara (Febrile Disorder Pattern)",
        "native_term": "ज्वर",
        "system_branch": "Ayurveda",
        "description": "Illustrative Ayurveda morbidity concept representing systemic pyrexia/febrile clinical presentation.",
        "synonyms": ["Pyrexia pattern", "Santapa", "Febrile syndrome"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-002",
        "medical_term": "Madhumeha (Metabolic Glycosuric Disorder)",
        "native_term": "मधुमेह",
        "system_branch": "Ayurveda",
        "description": "Illustrative Ayurveda Prameha sub-classification associated with sweet polyuria and metabolic imbalance.",
        "synonyms": ["Prameha variant", "Sweet urine disorder"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-003",
        "medical_term": "Tamaka Shwasa (Episodic Dyspnea Pattern)",
        "native_term": "तमक श्वास",
        "system_branch": "Ayurveda",
        "description": "Illustrative respiratory disorder characterized by paroxysmal wheezing and breathlessness.",
        "synonyms": ["Shwasa Roga", "Episodic airway constriction"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-004",
        "medical_term": "Amavata (Inflammatory Joint Morbidity)",
        "native_term": "आमवात",
        "system_branch": "Ayurveda",
        "description": "Illustrative musculoskeletal and systemic inflammatory disorder involving Ama and Vata vitiation.",
        "synonyms": ["Polyarticular swelling", "Sandhishotha pattern"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-005",
        "medical_term": "Amlapitta (Acid-Regurgitation Dyspepsia)",
        "native_term": "अम्लपित्त",
        "system_branch": "Ayurveda",
        "description": "Illustrative gastrointestinal pattern marked by sour eructation, heartburn, and epigastric discomfort.",
        "synonyms": ["Urdhwaga Amlapitta", "Hyperacidity pattern"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-006",
        "medical_term": "Pandu Roga (Pallor & Nutritional Depletion)",
        "native_term": "पाण्डुरोग",
        "system_branch": "Ayurveda",
        "description": "Illustrative systemic hematinic depletion pattern presenting with pallor and exertional fatigue.",
        "synonyms": ["Varna hani", "Pallor syndrome"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-007",
        "medical_term": "Ardita (Unilateral Facial Nerve Pattern)",
        "native_term": "अर्दित",
        "system_branch": "Ayurveda",
        "description": "Illustrative Vata-predominant neuromuscular pattern affecting unilateral facial motor symmetry.",
        "synonyms": ["Mukha vakrata", "Facial palsy pattern"],
    },
    {
        "terminology_code": "DEMO-NAM-SID-008",
        "medical_term": "Azhal Keelvayu (Inflammatory Arthropathy - Siddha)",
        "native_term": "அழல் கீல்வாயு",
        "system_branch": "Siddha",
        "description": "Illustrative Siddha clinical entity presenting with joint warmth, pain, and restricted mobility.",
        "synonyms": ["Keelvayu", "Siddha joint inflammation"],
    },
    {
        "terminology_code": "DEMO-NAM-SID-009",
        "medical_term": "Neerizhivu (Polyuric Metabolic Disorder - Siddha)",
        "native_term": "நீரிழிவு",
        "system_branch": "Siddha",
        "description": "Illustrative Siddha metabolic concept involving excessive urination and systemic thirst.",
        "synonyms": ["Madhumegam", "Siddha glycemic disorder"],
    },
    {
        "terminology_code": "DEMO-NAM-UNA-010",
        "medical_term": "Humma-e-Ghib (Tertian Febrile Pattern - Unani)",
        "native_term": "حمی غب",
        "system_branch": "Unani",
        "description": "Illustrative Unani intermittent febrile pattern attributed to bilious humor imbalance.",
        "synonyms": ["Bilious intermittent fever", "Humma"],
    },
    {
        "terminology_code": "DEMO-NAM-UNA-011",
        "medical_term": "Waja-ul-Mafasil (Joint Pain Syndrome - Unani)",
        "native_term": "وجع المفاصل",
        "system_branch": "Unani",
        "description": "Illustrative Unani musculoskeletal term covering articular pain and swelling.",
        "synonyms": ["Mafasil pain", "Unani arthralgia"],
    },
    {
        "terminology_code": "DEMO-NAM-AYU-012",
        "medical_term": "Ojas Kshaya (Systemic Vitality Depletion)",
        "native_term": "ओजस् क्षय",
        "system_branch": "Ayurveda",
        "description": "Illustrative traditional constitutional depletion concept without a direct biomedical equivalent.",
        "synonyms": ["Vitality loss", "Ojo-visramsa"],
    },
]

ILLUSTRATIVE_TM2_RECORDS = [
    {
        "terminology_code": "DEMO-TM2-DIS-101",
        "medical_term": "Traditional Medicine Febrile Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 Chapter 26 TM2 placeholder representing febrile disorders in traditional medicine.",
        "synonyms": ["TM2 Fever disorder", "Febrile pattern TM2"],
    },
    {
        "terminology_code": "DEMO-TM2-DIS-102",
        "medical_term": "Traditional Medicine Wasting-Thirst / Sweet Urine Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 TM2 metabolic disorder grouping characterized by polyuria and thirst.",
        "synonyms": ["TM2 Metabolic polyuria", "Xiao-ke / Madhumeha cluster"],
    },
    {
        "terminology_code": "DEMO-TM2-DIS-103",
        "medical_term": "Traditional Medicine Wheezing & Dyspnea Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 TM2 respiratory disorder classification for episodic dyspnea.",
        "synonyms": ["TM2 Dyspnea", "Asthmatic pattern TM2"],
    },
    {
        "terminology_code": "DEMO-TM2-DIS-104",
        "medical_term": "Traditional Medicine Bi / Articular Impediment Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 TM2 musculoskeletal impediment grouping for painful or swollen joints.",
        "synonyms": ["TM2 Joint impediment", "Articular disorder TM2"],
    },
    {
        "terminology_code": "DEMO-TM2-DIS-105",
        "medical_term": "Traditional Medicine Epigastric Acid-Distress Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 TM2 digestive pattern associated with epigastric burning and regurgitation.",
        "synonyms": ["TM2 Acid dyspepsia", "Stomach heat pattern"],
    },
    {
        "terminology_code": "DEMO-TM2-PAT-201",
        "medical_term": "Qi / Vital Energy & Blood Depletion Pattern (TM2)",
        "native_term": "",
        "system_branch": "TM2 Patterns",
        "description": "Illustrative ICD-11 TM2 constitutional pattern reflecting systemic pallor, weakness, and depletion.",
        "synonyms": ["TM2 Depletion pattern", "Vital deficiency pattern"],
    },
    {
        "terminology_code": "DEMO-TM2-PAT-202",
        "medical_term": "Wind-Stroke Facial Deviation Disorder (TM2)",
        "native_term": "",
        "system_branch": "TM2 Disorders",
        "description": "Illustrative ICD-11 TM2 neuromuscular entity describing acute facial asymmetry.",
        "synonyms": ["TM2 Facial paralysis pattern"],
    },
]


def seed_database(db: Session) -> None:
    """Seed illustrative demonstration systems, records, mappings, and demo users if absent."""
    settings = get_settings()
    if not settings.SEED_DEMO_DATA:
        return

    # 1. Seed Users (Admin + Practitioner)
    admin_user = db.query(User).filter(User.email == settings.DEMO_ADMIN_EMAIL).first()
    if not admin_user:
        admin_user = User(
            email=settings.DEMO_ADMIN_EMAIL,
            full_name="Vedika Shinde (Demo Admin)",
            organization="Team CodeVeda · AISSMS IOIT",
            role="admin",
            hashed_password=hash_password(settings.DEMO_ADMIN_PASSWORD),
            is_active=True,
        )
        db.add(admin_user)

    demo_user = db.query(User).filter(User.email == settings.DEMO_USER_EMAIL).first()
    if not demo_user:
        demo_user = User(
            email=settings.DEMO_USER_EMAIL,
            full_name="Dr. Aarav Kulkarni (Demo Practitioner)",
            organization="Ayush Clinic Sandbox EMR",
            role="user",
            hashed_password=hash_password(settings.DEMO_USER_PASSWORD),
            is_active=True,
        )
        db.add(demo_user)
    db.flush()

    # 2. Seed Terminology Systems
    namaste_sys = db.query(TerminologySystem).filter(TerminologySystem.code == "NAMASTE").first()
    if not namaste_sys:
        namaste_sys = TerminologySystem(
            code="NAMASTE",
            name="NAMASTE (National AYUSH Morbidity and Standardized Terminologies Electronic)",
            version="Illustrative-Demo-2026",
            authority="Ministry of AYUSH, Government of India (Demo Placeholder)",
            description=(
                "Standardized terminologies for Ayurveda, Siddha, and Unani systems. "
                "Local entries marked DEMO-NAM-* are illustrative placeholders for hackathon testing."
            ),
            source_url="https://namstp.ayush.gov.in/",
            is_demo_data=True,
        )
        db.add(namaste_sys)

    tm2_sys = db.query(TerminologySystem).filter(TerminologySystem.code == "ICD11-TM2").first()
    if not tm2_sys:
        tm2_sys = TerminologySystem(
            code="ICD11-TM2",
            name="WHO ICD-11 Chapter 26: Traditional Medicine Conditions (TM2)",
            version="Illustrative-Demo-2026",
            authority="World Health Organization (Live API configurable via credentials)",
            description=(
                "International Classification of Diseases 11th Revision, Traditional Medicine Module 2. "
                "Local entries marked DEMO-TM2-* are illustrative placeholders when WHO API credentials are absent."
            ),
            source_url="https://icd.who.int/icdapi",
            is_demo_data=True,
        )
        db.add(tm2_sys)
    db.flush()

    # 3. Seed Terminology Records (idempotent)
    code_to_record: dict[str, TerminologyRecord] = {}
    for item in ILLUSTRATIVE_NAMASTE_RECORDS:
        existing = (
            db.query(TerminologyRecord)
            .filter(
                TerminologyRecord.system_id == namaste_sys.id,
                TerminologyRecord.terminology_code == item["terminology_code"],
            )
            .first()
        )
        if not existing:
            existing = TerminologyRecord(
                system_id=namaste_sys.id,
                terminology_code=item["terminology_code"],
                medical_term=item["medical_term"],
                native_term=item["native_term"],
                system_branch=item["system_branch"],
                description=item["description"],
                synonyms_json=json.dumps(item["synonyms"]),
                source_reference="Illustrative NAMASTE Demonstration Dataset (Non-Official)",
                source_url="https://namstp.ayush.gov.in/",
                is_demo_data=True,
                is_live_cached=False,
            )
            db.add(existing)
            db.flush()
        code_to_record[item["terminology_code"]] = existing

    for item in ILLUSTRATIVE_TM2_RECORDS:
        existing = (
            db.query(TerminologyRecord)
            .filter(
                TerminologyRecord.system_id == tm2_sys.id,
                TerminologyRecord.terminology_code == item["terminology_code"],
            )
            .first()
        )
        if not existing:
            existing = TerminologyRecord(
                system_id=tm2_sys.id,
                terminology_code=item["terminology_code"],
                medical_term=item["medical_term"],
                native_term=item["native_term"],
                system_branch=item["system_branch"],
                description=item["description"],
                synonyms_json=json.dumps(item["synonyms"]),
                source_reference="Illustrative ICD-11 TM2 Demonstration Dataset (Non-Official)",
                source_url="https://icd.who.int/icdapi",
                is_demo_data=True,
                is_live_cached=False,
            )
            db.add(existing)
            db.flush()
        code_to_record[item["terminology_code"]] = existing

    # 4. Seed Mapping Sources
    demo_source = db.query(MappingSource).filter(MappingSource.name == "AYUBridge Illustrative Pilot Crosswalk").first()
    if not demo_source:
        demo_source = MappingSource(
            name="AYUBridge Illustrative Pilot Crosswalk",
            source_type="illustrative_dataset",
            citation=(
                "Team CodeVeda Hackathon Demonstration Crosswalk (Non-official). "
                "Represents transparent status classification without fabricating official codes."
            ),
            reference_url="https://icd.who.int/icdapi",
            is_official=False,
        )
        db.add(demo_source)
        db.flush()

    # 5. Seed Mapping Relationships if none exist yet
    existing_mappings_count = db.query(MappingRelationship).count()
    if existing_mappings_count == 0:
        seed_mappings = [
            (
                "DEMO-NAM-AYU-001",
                "DEMO-TM2-DIS-101",
                "validated",
                "equivalent",
                "Illustrative pilot-validated alignment: both concepts describe systemic febrile clinical presentation.",
                "Illustrative Pilot Crosswalk Note #1 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-002",
                "DEMO-TM2-DIS-102",
                "validated",
                "equivalent",
                "Illustrative pilot-validated alignment: Madhumeha aligns conceptually with TM2 sweet-urine / wasting-thirst disorder grouping.",
                "Illustrative Pilot Crosswalk Note #2 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-003",
                "DEMO-TM2-DIS-103",
                "validated",
                "equivalent",
                "Illustrative pilot-validated alignment: episodic wheezing and dyspnea overlap across both traditional medicine frameworks.",
                "Illustrative Pilot Crosswalk Note #3 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-004",
                "DEMO-TM2-DIS-104",
                "partial",
                "narrower",
                "Partial alignment: Amavata is a specific systemic inflammatory arthropathy, whereas TM2 Bi disorder covers broader articular impediments.",
                "Illustrative Partial Scope Analysis #4 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-005",
                "DEMO-TM2-DIS-105",
                "partial",
                "related",
                "Partial alignment: Amlapitta shares symptomatic features with TM2 epigastric acid-distress, but Pitta pathogenesis differs.",
                "Illustrative Partial Scope Analysis #5 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-006",
                "DEMO-TM2-PAT-201",
                "partial",
                "broader",
                "Partial alignment: Pandu Roga maps partially to TM2 depletion pattern; clinical sub-typing is required before exchange.",
                "Illustrative Partial Scope Analysis #6 (Demo Only)",
            ),
            (
                "DEMO-NAM-AYU-007",
                "DEMO-TM2-PAT-202",
                "unverified",
                "related",
                "Unverified candidate mapping: Ardita shows symptomatic similarity to TM2 facial deviation, awaiting official terminology committee verification.",
                "Candidate Review Queue #7 (Unverified Demo)",
            ),
            (
                "DEMO-NAM-SID-008",
                "DEMO-TM2-DIS-104",
                "partial",
                "narrower",
                "Partial alignment: Siddha Azhal Keelvayu represents an inflammatory subtype within broader TM2 articular impediment concepts.",
                "Illustrative Siddha Crosswalk #8 (Demo Only)",
            ),
            (
                "DEMO-NAM-SID-009",
                "DEMO-TM2-DIS-102",
                "validated",
                "equivalent",
                "Illustrative pilot-validated alignment: Siddha Neerizhivu corresponds to TM2 polyuric metabolic disorder grouping.",
                "Illustrative Siddha Crosswalk #9 (Demo Only)",
            ),
            (
                "DEMO-NAM-UNA-010",
                None,
                "unmapped",
                "no_equivalent",
                "No verified equivalent found in local TM2 dataset for intermittent bilious fever Humma-e-Ghib. Preserved transparently as unmapped.",
                "Transparency Policy: No Verified Equivalent",
            ),
            (
                "DEMO-NAM-UNA-011",
                "DEMO-TM2-DIS-104",
                "unverified",
                "related",
                "Unverified candidate alignment between Unani Waja-ul-Mafasil and TM2 articular impediment; requires clinical review.",
                "Candidate Review Queue #11 (Unverified Demo)",
            ),
            (
                "DEMO-NAM-AYU-012",
                None,
                "unmapped",
                "no_equivalent",
                "No verified equivalent found: Ojas Kshaya is an Ayurveda-specific constitutional concept without a direct ICD-11 TM2 target code.",
                "Transparency Policy: No Verified Equivalent",
            ),
        ]

        for src_code, tgt_code, status, rel_type, explanation, evidence in seed_mappings:
            src = code_to_record[src_code]
            tgt = code_to_record.get(tgt_code) if tgt_code else None
            db.add(
                MappingRelationship(
                    source_record_id=src.id,
                    target_record_id=tgt.id if tgt else None,
                    mapping_source_id=demo_source.id,
                    mapping_status=status,
                    relationship_type=rel_type,
                    explanation=explanation,
                    evidence_reference=evidence,
                    is_demo_data=True,
                    reviewed_by_user_id=admin_user.id if status == "validated" else None,
                )
            )

    # 6. Seed initial SearchHistory & AuditLog entries so dashboard isn't empty on first boot
    if db.query(SearchHistory).count() == 0:
        db.add_all(
            [
                SearchHistory(
                    user_id=demo_user.id,
                    query_text="Madhumeha",
                    system_filter="NAMASTE",
                    status_filter="ALL",
                    result_count=1,
                    data_mode="demo",
                ),
                SearchHistory(
                    user_id=demo_user.id,
                    query_text="Jwara",
                    system_filter="ALL",
                    status_filter="validated",
                    result_count=2,
                    data_mode="demo",
                ),
                SearchHistory(
                    user_id=admin_user.id,
                    query_text="Ojas Kshaya",
                    system_filter="NAMASTE",
                    status_filter="unmapped",
                    result_count=1,
                    data_mode="demo",
                ),
            ]
        )

    if db.query(AuditLog).count() == 0:
        db.add(
            AuditLog(
                user_id=admin_user.id,
                action="DEMO_DATASET_SEEDED",
                resource_type="terminology_database",
                resource_id="initial",
                status="success",
                ip_address="127.0.0.1",
                details_json=json.dumps(
                    {
                        "note": "Seeded clearly labelled illustrative demonstration dataset.",
                        "namaste_records": len(ILLUSTRATIVE_NAMASTE_RECORDS),
                        "tm2_records": len(ILLUSTRATIVE_TM2_RECORDS),
                    }
                ),
            )
        )

    db.commit()
