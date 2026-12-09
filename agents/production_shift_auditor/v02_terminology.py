"""PSAA v0.2 professional terminology. One identifier, three display names.

Display order is Russian, professional technical English, simplified Chinese.
Calculation keys are technical identifiers. Display names are not calculation keys.
Chinese wording is working technical terminology pending specialist review.
"""

from __future__ import annotations

from dataclasses import dataclass


TERMINOLOGY_SCHEMA_VERSION = "psaa.professional_terminology.v0.2"
DISPLAY_LANGUAGE_ORDER: tuple[str, ...] = ("ru", "en", "zh_cn")
CHINESE_REVIEW_STATUS = "WORKING_TECHNICAL_TERMINOLOGY_PENDING_SPECIALIST_REVIEW"


@dataclass(frozen=True)
class ProfessionalTerm:
    technical_identifier: str
    ru: str
    en: str
    zh_cn: str
    group: str
    chinese_review_status: str = CHINESE_REVIEW_STATUS

    def display_lines(self) -> tuple[str, str, str, str]:
        return (self.ru, self.en, self.zh_cn, self.technical_identifier)


def _terms(*rows: tuple[str, str, str, str, str]) -> tuple[ProfessionalTerm, ...]:
    return tuple(ProfessionalTerm(*row) for row in rows)


TERMS: tuple[ProfessionalTerm, ...] = _terms(
    ("B01", "Идентификация проекта и производственного события", "Project and Execution Event Identity", "项目与生产事件识别", "block"),
    ("B02", "Организационный контекст и исполнители", "Organizational Context and Performers", "组织环境与作业人员", "block"),
    ("B03", "Инженерный контекст и рабочая документация", "Engineering Context and Construction Documentation", "工程上下文与施工文件", "block"),
    ("B04", "Пространственная идентификация", "Spatial Identification", "空间识别", "block"),
    ("B05", "Договорная работа и технологическая операция", "Contract Work and Technological Operation", "合同工作与工艺工序", "block"),
    ("B06", "Физический результат", "Physical Result", "实物成果", "block"),
    ("B07", "Трудозатраты и персональный учёт", "Labor Hours and Personal Attribution", "人工工时与个人核算", "block"),
    ("B08", "Экономика исполнения", "Execution Economics", "施工经济性", "block"),
    ("B09", "Доказательства, история и повторное исполнение", "Evidence, History and Repeated Execution", "证据、历史与重复施工", "block"),
    ("B10", "Результаты профессиональных проверок", "Professional Check Results", "专业检查结果", "block"),
    ("B11", "Достаточность производственной информации", "Production Information Sufficiency", "生产信息充分性", "block"),
    ("B12", "Профессиональная рекомендация и управленческая приёмка", "Professional Recommendation and Managerial Acceptance", "专业建议与管理验收", "block"),
    ("B13", "Производственная память", "Production Memory", "生产记忆", "block"),
    ("K01", "Полнота и правильность записи", "Record Completeness and Accuracy", "记录完整性与准确性", "criterion"),
    ("K02", "Технологическая логика операций", "Technological Consistency of Operations", "工序技术逻辑一致性", "criterion"),
    ("K03", "Чертёж и пространственная привязка", "Drawing and Spatial Referencing", "图纸与空间定位", "criterion"),
    ("K04", "Физические объёмы и МТР", "Physical Quantities and Material Resources", "实物工程量与物资资源", "criterion"),
    ("K05", "Доказательства и качество результата", "Execution Evidence and Result Quality", "施工证据与成果质量", "criterion"),
    ("K06", "Баланс трудозатрат и производственная мощность звена", "Labor-Hour Balance and Crew Capacity", "工时平衡与班组生产能力", "criterion"),
    ("K07", "Повторный учёт за весь проект", "Project-Wide Duplicate Accounting Control", "全项目重复计量与工时核查", "criterion"),
    ("K08", "Независимая инженерная оценка и обоснованность заявленных трудозатрат", "Independent Engineering Assessment and Justification of Claimed Labor Hours", "申报人工工时的独立工程评估与合理性审核", "criterion"),
    ("K09", "Нулевой выпуск и простой", "Zero Output and Idle Time", "零产出与停工待工时间", "criterion"),
    ("K10", "Переделки и дополнительные работы", "Rework and Additional Works", "返工与额外工程", "criterion"),
    ("K11", "Экономика смены и месяца", "Shift and Monthly Execution Economics", "班次与月度施工经济性", "criterion"),
    ("K12", "Решение по операциям и часам", "Operation and Labor-Hour Assessment", "工序与人工工时审核结论", "criterion"),
    ("K13", "Применимость ревизии рабочей документации", "Construction Drawing Revision Applicability", "施工图版本适用性", "criterion"),
    ("K14", "Визуальная реконструируемость исполнения", "Visual Reconstructability of Executed Works", "已完工程的可视化重建能力", "criterion"),
    ("K15", "Документальная достаточность", "Documentation Sufficiency", "工程资料完整性与充分性", "criterion"),
    ("K16", "Достаточность для расчётного контура", "Payroll Input Readiness", "薪资核算数据完备性", "criterion"),
    ("S01", "Математическая целостность", "Mathematical Integrity", "工时数学一致性", "skill"),
    ("S02", "Технологическая целостность", "Technological Integrity", "工艺技术一致性", "skill"),
    ("S03", "Физическая целостность", "Physical Integrity", "实物工程完整性", "skill"),
    ("S04", "Стоимость исполнения", "Execution Cost", "施工成本核算", "skill"),
    ("S05", "Временная целостность", "Temporal Integrity", "时间完整性", "skill"),
    ("S06", "Статистическая аномалия", "Statistical Anomaly", "统计异常识别", "skill"),
    ("S07", "Причинный анализ", "Root Cause Analysis", "原因分析", "skill"),
    ("S08", "Проверка доказательств", "Evidence Validation", "证据验证", "skill"),
    ("S09", "Рекомендация по приёмке", "Acceptance Recommendation", "验收建议", "skill"),
    ("S10", "Классификация операций", "Operation Classification", "工序分类", "skill"),
    ("S11", "Ориентир трудоёмкости", "Labor Benchmark", "人工工时基准", "skill"),
    ("S11_LABOR_RESEARCH", "Независимое исследование источников и инженерное нормирование трудоёмкости", "Independent Labor Research and Engineering Estimation", "独立人工工时研究与工程测算", "skill"),
    ("APPROVED_PRODUCTION_NORM", "Утверждённая производственная норма", "Approved Production Norm", "已批准的生产定额", "status"),
    ("APPLICABLE_EXTERNAL_REFERENCE", "Применимый внешний ориентир", "Applicable External Reference", "适用的外部参考", "status"),
    ("VERIFIED_HISTORICAL_OBSERVATION", "Проверенное историческое наблюдение", "Verified Historical Observation", "已核实的历史观测", "status"),
    ("DOCUMENTED_ENGINEERING_ESTIMATE", "Документированный инженерный расчёт", "Documented Engineering Estimate", "有依据的工程测算", "status"),
    ("UNVERIFIED_RESEARCH_CANDIDATE", "Непроверенный исследовательский кандидат", "Unverified Research Candidate", "未核实的研究候选", "status"),
    ("INSUFFICIENT_BASIS", "Недостаточное основание", "Insufficient Basis", "依据不足", "status"),
    ("psaa_external_labor_research", "Внешнее исследование трудоёмкости", "External Labor Research", "外部人工工时研究", "skill"),
    ("RESEARCH_NOT_AUTHORIZED", "Исследование не разрешено", "Research Not Authorized", "研究未获授权", "status"),
    ("PROVIDER_NOT_CONFIGURED", "Поставщик исследования не настроен", "Research Provider Not Configured", "研究提供方未配置", "status"),
    ("CREDENTIALS_NOT_AVAILABLE", "Учётные данные исследования недоступны", "Research Credentials Not Available", "研究凭证不可用", "status"),
    ("RESEARCH_BUDGET_EXHAUSTED", "Бюджет исследования исчерпан", "Research Budget Exhausted", "研究预算已用尽", "status"),
    ("RESEARCH_GRANT_EXHAUSTED", "Исследовательское полномочие исчерпано", "Research Grant Exhausted", "研究授权已用尽", "status"),
    ("RESEARCH_LIMITS_NOT_ENFORCEABLE", "Лимиты исследования не обеспечиваются", "Research Limits Not Enforceable", "研究限额无法保证", "status"),
    ("SOURCE_NOT_FOUND", "Источник исследования не найден", "Research Source Not Found", "未找到研究来源", "status"),
    ("SOURCE_ACCESS_RESTRICTED", "Доступ к источнику ограничен", "Source Access Restricted", "来源访问受限", "status"),
    ("SOURCE_CONTENT_NOT_RETRIEVED", "Содержание источника не получено", "Source Content Not Retrieved", "未取得来源内容", "status"),
    ("EXTRACTION_NOT_VERIFIED", "Извлечение не подтверждено содержанием", "Extraction Not Verified Against Content", "提取结果未经原文核实", "status"),
    ("SOURCE_NOT_APPLICABLE", "Источник неприменим к операции", "Source Not Applicable To Operation", "来源不适用于该工序", "status"),
    ("PARAMETER_NOT_CONFIRMED_IN_SOURCE", "Параметры источника не подтверждают заданный контекст", "Source Parameters Do Not Confirm The Stated Context", "来源参数未证实所述工程条件", "status"),
    ("INSUFFICIENT_ENGINEERING_CONTEXT", "Недостаточно инженерного контекста", "Insufficient Engineering Context", "工程上下文不足", "status"),
    ("INDEPENDENT_ESTIMATE_AVAILABLE", "Независимый ориентир доступен", "Independent Estimate Available", "已获得独立工时参考", "status"),
    ("S12", "Производственная память", "Production Intelligence", "生产情报", "skill"),
    ("PASS", "Проверка выполнена и достаточна в заявленных границах", "Check Passed Within Stated Bounds", "在所述范围内检查通过", "status"),
    ("FAIL", "Установленное несоответствие", "Established Nonconformity", "已确认不符合", "status"),
    ("INSUFFICIENT_DATA", "Недостаточно данных", "Insufficient Data", "数据不足", "status"),
    ("REVIEW_REQUIRED", "Требуется профессиональная оценка", "Professional Review Required", "需专业复核", "status"),
    ("NOT_APPLICABLE", "Критерий неприменим", "Not Applicable", "不适用", "status"),
    ("NOT_EVALUATED", "Проверка не выполнялась", "Not Evaluated", "未评估", "status"),
    ("recommended_labor", "Рекомендовано к приёмке", "Recommended for Acceptance", "建议验收", "labor_category"),
    ("pending_justification_labor", "Требуется дополнительное обоснование", "Pending Justification", "待补充依据", "labor_category"),
    ("rejected_claim_labor", "Рекомендовано отклонить производственное заявление", "Recommended Claim Rejection", "建议驳回生产申报", "labor_category"),
    ("separately_validated_idle_labor", "Отдельно подтверждённый простой", "Separately Validated Idle Time", "单独核实的待工时间", "labor_category"),
    ("unaudited_labor", "Непроверенные трудозатраты", "Unaudited Labor Hours", "未审核人工工时", "labor_category"),
    ("R1", "Текстовая локализация", "Textual Localization", "文本定位", "reconstruction"),
    ("R2", "Пространственная привязка на исходном чертеже", "Spatial Reference on the Source Drawing", "原图空间定位", "reconstruction"),
    ("R3", "Геометрическая реконструкция физических элементов", "Geometric Reconstruction of Physical Elements", "实物构件几何重建", "reconstruction"),
    ("Work_Permit_Required", "Необходимость наряда-допуска", "Permit to Work Requirement", "作业许可证办理要求", "permit"),
    ("Work_Permit_Number", "Номер наряда-допуска", "Permit to Work Number", "作业许可证编号", "permit"),
    ("Work_Permit_Type", "Вид разрешённых работ", "Authorized Work Type", "许可作业类型", "permit"),
    ("Work_Permit_Valid_From", "Начало срока действия", "Permit Valid From", "作业许可证生效时间", "permit"),
    ("Work_Permit_Valid_To", "Окончание срока действия", "Permit Valid Until", "作业许可证有效截止时间", "permit"),
    ("Work_Permit_Status", "Статус наряда-допуска", "Permit Status", "作业许可证状态", "permit"),
    ("Work_Permit_Reference", "Ссылка на наряд-допуск", "Permit Document Reference", "作业许可证文件引用", "permit"),
    ("PERMIT_NOT_REQUIRED", "Наряд-допуск не требуется", "Permit Not Required", "无需作业许可证", "permit_state"),
    ("PERMIT_REQUIREMENT_UNKNOWN", "Необходимость наряда-допуска неизвестна", "Permit Requirement Unknown", "作业许可证要求未知", "permit_state"),
    ("PERMIT_REQUIRED_INFORMATION_MISSING", "Наряд-допуск требуется, сведения отсутствуют", "Permit Required, Information Missing", "需要作业许可证但资料缺失", "permit_state"),
    ("PERMIT_METADATA_AVAILABLE", "Метаданные наряда-допуска доступны", "Permit Metadata Available", "作业许可证元数据可用", "permit_state"),
    ("PERMIT_APPLICABILITY_NOT_VERIFIED", "Применимость наряда-допуска не проверена", "Permit Applicability Not Verified", "作业许可证适用性未核实", "permit_state"),
    ("PERMIT_APPLICABILITY_VERIFIED", "Применимость проверена в границах имеющихся доказательств", "Permit Applicability Verified Within Available Evidence", "在现有证据范围内适用性已核实", "permit_state"),
    ("PERMIT_CONFIRMED_CONFLICT", "Подтверждённый конфликт наряда-допуска", "Confirmed Permit Conflict", "已确认的作业许可证冲突", "permit_state"),
    ("Claimed_Operation_Labor", "Заявленная трудоёмкость операции", "Claimed Operation Labor Hours", "申报工序人工工时", "labor_assessment"),
    ("Estimated_Operation_Labor", "Независимая расчётная трудоёмкость", "Independently Estimated Labor Hours", "独立测算人工工时", "labor_assessment"),
    ("Labor_Lower_Bound", "Нижняя граница трудоёмкости", "Lower Labor Requirement Bound", "合理人工工时下限", "labor_assessment"),
    ("Labor_Upper_Bound", "Верхняя граница трудоёмкости", "Upper Labor Requirement Bound", "合理人工工时上限", "labor_assessment"),
    ("Labor_Benchmark_Source", "Источник независимой трудоёмкости", "Labor Benchmark Source", "人工工时基准来源", "labor_assessment"),
    ("Labor_Benchmark_Applicability", "Условия применимости трудоёмкости", "Labor Benchmark Applicability", "人工工时基准适用条件", "labor_assessment"),
    ("Labor_Overrun_Ratio", "Коэффициент отношения заявленного труда к ориентиру", "Claimed-to-Benchmark Labor Ratio", "申报工时与基准工时比值", "labor_assessment"),
    ("Labor_Variance", "Отклонение трудоёмкости", "Labor Hours Variance", "人工工时偏差", "labor_assessment"),
    ("Labor_Cost_Variance", "Стоимость отклонения трудоёмкости", "Labor Cost Variance", "人工成本偏差", "labor_assessment"),
    ("Labor_Requiring_Justification", "Трудозатраты, требующие дополнительного обоснования", "Labor Hours Requiring Further Justification", "需进一步提供依据的人工工时", "labor_assessment"),
    ("Labor_Requirement_Assessment", "Заключение об обоснованности труда", "Labor Requirement Assessment", "人工工时合理性专业评估", "labor_assessment"),
    ("Spatial_Reference", "Пространственная разметка на рабочей документации", "Spatial Markup on Construction Drawings", "施工图空间定位标注", "field"),
    ("Project_Code", "Код проекта", "Project Code", "项目代码", "field"),
    ("Work_Date", "Дата исполнения", "Work Date", "作业日期", "field"),
    ("Crew_ID", "Код звена", "Crew Identifier", "班组编号", "field"),
    ("Work_Assignment_ID", "Производственное сменное задание", "Work Assignment Identifier", "作业任务编号", "field"),
    ("Worker_ID", "Постоянный идентификатор работника", "Worker Identifier", "作业人员永久标识", "field"),
    ("Source_Record_ID", "Идентификатор строки источника", "Source Record Identifier", "源记录标识", "field"),
    ("System_Label", "Заявленная метка системы", "Declared System Label", "申报系统标签", "field"),
    ("IWP_ID", "Пакет работ", "Installation Work Package Identifier", "施工工作包编号", "field"),
    ("BoQ_Code", "Код позиции ведомости объёмов", "Bill of Quantities Code", "工程量清单编码", "field"),
    ("Operation_Raw_Name", "Исходное наименование операции", "Original Operation Name", "工序原始名称", "field"),
    ("Operation_Quantity", "Количество технологической операции", "Operation Quantity", "工序数量", "field"),
    ("Operation_Unit", "Единица операции", "Operation Unit", "工序计量单位", "field"),
    ("Operation_Main_Parameter", "Главный параметр операции", "Operation Main Parameter", "工序主要参数", "field"),
    ("Direct_Work_Hours", "Прямые часы источника", "Direct Work Hours", "直接作业小时", "field"),
    ("Productive_Labor_Hours", "Производительные часы", "Productive Labor Hours", "有效作业小时", "field"),
    ("Idle_Hours", "Часы простоя", "Idle Hours", "停工待工小时", "field"),
    ("Idle_Reason", "Заявленная причина простоя", "Declared Idle Reason", "申报停工原因", "field"),
    ("RD_Document_Code", "Код документа рабочей документации", "Construction Drawing Document Code", "施工图文件编号", "field"),
    ("RD_Revision", "Ревизия рабочей документации", "Construction Drawing Revision", "施工图版本", "field"),
    ("RD_Effective_Date", "Дата вступления ревизии в силу", "Revision Effective Date", "版本生效日期", "field"),
    ("General_Log_Readiness", "Достаточность для общего журнала работ", "General Work Log Readiness", "施工日志资料充分性", "field"),
    ("As_Built_Readiness", "Достаточность исполнительной документации", "As-Built Documentation Readiness", "竣工资料充分性", "field"),
    ("Payroll_Input_Readiness", "Достаточность для расчётного контура", "Payroll Input Readiness", "薪资核算输入充分性", "field"),
    ("PERMIT_WORK_TYPE_CONFLICT", "Конфликт заявленного и разрешённого вида работ", "Claimed and Authorized Work Type Conflict", "申报作业类型与许可作业类型冲突", "reason"),
    ("PERMIT_OUTSIDE_VALID_PERIOD", "Дата работ вне срока действия допуска", "Work Date Outside Permit Validity", "作业日期超出许可证有效期", "reason"),
    ("LABOR_REQUIRES_JUSTIFICATION", "Превышение ориентира требует обоснования", "Labor Overrun Requires Justification", "超出基准的人工需补充依据", "reason"),
    ("PROFESSIONAL_ESCALATION", "Профессиональная эскалация", "Professional Escalation", "专业升级处理", "reason"),
    ("PERMIT_DATE_COVERS_WORK_DATE", "Срок допуска покрывает дату работ", "Permit Validity Covers the Work Date", "许可证有效期覆盖作业日期", "reason"),
    ("REVISION_NOT_EFFECTIVE_ON_WORK_DATE", "Ревизия не действовала на дату работ", "Revision Not Effective on the Work Date", "版本在作业日期尚未生效", "reason"),
    ("ZERO_OUTPUT_UNCLASSIFIED", "Нулевой выпуск не классифицирован", "Zero Output Unclassified", "零产出未分类", "reason"),
    ("POTENTIAL_DUPLICATE", "Потенциальный повторный учёт", "Potential Duplicate Accounting", "可能的重复计量", "reason"),
    ("NORM_NOT_CREATED", "Норматив не создан", "Norm Not Created", "未形成定额", "reason"),
)
TERMS_BY_ID: dict[str, ProfessionalTerm] = {term.technical_identifier: term for term in TERMS}

MANDATORY_GROUPS: tuple[str, ...] = (
    "block",
    "criterion",
    "skill",
    "status",
    "labor_category",
    "reconstruction",
    "permit",
    "permit_state",
    "labor_assessment",
    "reason",
)


def term(technical_identifier: str) -> ProfessionalTerm:
    try:
        return TERMS_BY_ID[technical_identifier]
    except KeyError as exc:
        raise KeyError(technical_identifier) from exc


def display_name(technical_identifier: str, language: str) -> str:
    item = term(technical_identifier)
    if language == "ru":
        return item.ru
    if language == "en":
        return item.en
    if language == "zh_cn":
        return item.zh_cn
    raise KeyError(language)


def terminology_registry_complete() -> bool:
    if len(TERMS_BY_ID) != len(TERMS):
        return False
    for group in MANDATORY_GROUPS:
        if not any(item.group == group for item in TERMS):
            return False
    for item in TERMS:
        lines = item.display_lines()
        if lines[0] == "" or lines[1] == "" or lines[2] == "":
            return False
        if lines[3] != item.technical_identifier:
            return False
        if item.chinese_review_status != CHINESE_REVIEW_STATUS:
            return False
        if len({lines[0], lines[1], lines[2], lines[3]}) < 4:
            return False
    required = (
        "K01", "K02", "K03", "K04", "K05", "K06", "K07", "K08",
        "K09", "K10", "K11", "K12", "K13", "K14", "K15", "K16",
        "S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08",
        "S09", "S10", "S11", "S12",
        "B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08",
        "B09", "B10", "B11", "B12", "B13",
        "Work_Permit_Required", "Work_Permit_Number", "Work_Permit_Type",
        "Work_Permit_Valid_From", "Work_Permit_Valid_To", "Work_Permit_Status",
        "Work_Permit_Reference", "Spatial_Reference", "Work_Assignment_ID",
        "Claimed_Operation_Labor", "Estimated_Operation_Labor",
    )
    return all(identifier in TERMS_BY_ID for identifier in required)
