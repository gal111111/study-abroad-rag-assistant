# Study-Abroad Consulting Knowledge Base

## Service Pipeline

The consulting service starts with a discovery call. The consultant records the
student's target country, intended major, current GPA, language score, budget,
career goal, application timeline, and family constraints. After the discovery
call, the consultant prepares a first school list and explains the admission
risk level for each option. The recommended pipeline is consultation,
background assessment, school matching, document planning, application
submission, interview preparation, offer comparison, visa preparation, and
post-arrival follow-up.

## School List Review Checklist

Before recommending a school list, the consultant should check five areas:
academic fit, admission competitiveness, budget fit, location preference, and
career value. A balanced school list should usually include reach schools,
target schools, and safer options. The consultant should not recommend only
high-ranking schools if the student's GPA, language score, or prerequisite
courses do not support the plan.

## UK Master Application Documents

For a UK master's application, common documents include passport information,
academic transcripts, degree certificate or enrollment certificate, personal
statement, CV, recommendation letters, IELTS or other language test report,
portfolio when required, and supplementary forms requested by the university.
If the student has not graduated, a predicted graduation certificate or
enrollment certificate is usually used first. Final transcripts and degree
documents may be submitted later as conditions for offer confirmation.

## Hong Kong Master Application Notes

Hong Kong master's applications are usually competitive and timeline-sensitive.
Students should prepare transcripts, degree or enrollment proof, English test
scores, CV, personal statement, recommendation letters, and programme-specific
materials. Business analytics and AI-related programmes often care about
quantitative background, programming experience, mathematics, statistics,
database knowledge, and project experience. Applicants should apply early when
rolling admission is used.

## Country Comparison: Hong Kong and UK

Hong Kong is attractive for students who want to stay close to Mainland China,
build a Greater Bay Area network, and finish a master's degree within a compact
timeline. The UK is attractive for students who want broader programme choices,
longer international exposure, and access to a larger range of universities.
The final recommendation should consider budget, programme fit, career plan,
visa policy, language readiness, and family preference.

## Document Review Guidance

The personal statement should explain motivation, academic preparation, project
experience, career plan, and why the target programme is suitable. A weak
statement often lists achievements without connecting them to the programme. A
strong statement uses concrete evidence: course projects, internships, research
experience, programming work, competition results, and clear learning goals.

## Follow-Up and Conversion Workflow

After the first consultation, staff should record the student's status and next
action. Follow-up can include document reminders, school list confirmation,
deadline alerts, application progress updates, offer analysis, and visa
preparation. A good system should track ownership, status, next contact time,
and important notes so that student service does not depend only on memory or
chat history.

## AI Assistant Guardrails

The AI assistant should not invent admission requirements. If retrieved context
does not contain enough information, it should ask the consultant to verify the
latest official university page. It should avoid guaranteeing admission,
scholarships, visa approval, or employment outcomes. The assistant should be
used to summarize, retrieve, and draft, while final consulting advice remains
under human review.

## Data Schema Notes

A practical consulting platform can separate users, student profiles, school
recommendations, consultation records, follow-up tasks, knowledge documents,
and AI query logs. Useful indexes include student status, assigned consultant,
next follow-up time, target country, and created date. Migration scripts should
be idempotent so that running the migration more than once does not duplicate
records or corrupt existing data.

## AI Gateway Reliability

An AI gateway should include request deduplication, rate limiting, retry
control, timeout handling, and structured logging. Deduplication reduces
repeated calls when the same question is submitted several times. Rate limiting
protects the system from accidental bursts. Retry control should be conservative
because repeated LLM calls can quickly increase cost.

## 香港碩士申請文件

香港碩士申請通常需要學歷證明、成績單、履歷和個人陳述。部分課程要求英語能力證明及推薦信。文件格式、推薦人數和提交方式應向目標院校確認。

## 留學預算與學校比較

比較學校時記錄學費、住宿、日常生活費和獎學金。估算總預算後，再核對學術方向、地點、實習支援與個人目標。
