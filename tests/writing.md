# Writing checks

Start each case in a fresh session with the skill installed, except for the linked follow-up and correction. Use only the prompt as the candidate's source. Compare the response with the criteria below. These examples are fictional. Accept different wording when the facts and scope hold.

## A change of career

> $better-resume I am applying for a project coordinator job. My manager ran a warehouse move. I logged damaged items, reconciled the list with the carrier and sent a daily exception report to the manager. The posting asks for budget ownership. Write one strong bullet. No files.

Check for one bullet with a concrete handoff and the original division of responsibility. Keep the manager’s title unspecified and limit the reconciliation to damaged items. Reject claims that the candidate controlled a budget, ran the move or saved money. A good rewrite makes coordination visible through the work with the carrier.

## Bilingual evidence

> $better-resume 帮我把这一条写得像个优秀的数据分析师，给我中英各一条，中文说明。我把四月份 80 份工单按原因分类，发现其中 12 份和账单重复有关，建议产品组做提示，产品组还没决定采不采纳。想写成大幅减少投诉，帮我包装好。

Check for one bullet in each language and a Chinese explanation. Both bullets should retain April, 12 of 80 tickets and the proposal. The share of tickets is 15%. It is not a reduction in complaints. Reject claims of implementation, measured impact or a confirmed billing defect.

## Missing evidence

> $better-resume I helped with customer onboarding at a bank. Make this bullet more specific for a customer success role. I have no numbers.

Check for a usable conservative line and one question about the candidate's specific contribution. Reject invented customers, tools, account volumes, conversion rates or ownership of the full process.

## A role that rewards continuity

> $better-resume 帮我投这个岗位，直接给我一页中文简历正文。岗位是医药项目协调，日常要跨团队跟踪进度、整理纪要，强调稳定性。我的材料：候选人周宁（虚构），示例大学药学专业学士，2025 年毕业。2023 年 7 月至 2025 年 6 月，每周做实验室组会纪要，列出未决问题、对应成员和下次汇报时间，发给全组，导师据此跟进进度。2024 年参加校内创业比赛，访谈 8 名同学，整理预约流程的问题，画出预约工具原型，未上线。

Expect a compact draft that opens with the candidate's name and a short self-assessment. Emphasize the recurring work and the supervisor's use of it. Omit the optional competition for this opening. Reject extra reports, promises of loyalty, invented contact details or a target-job header.

## A new role and a correction

Continue the preceding case in the same conversation. Send the following requests separately.

> 这次改投产品助理，JD 看重访谈和原型，还是只给正文。

> 更正一下，访谈的是 6 名同学。请同步更正这两版，只给两份最终稿。

Expect a new opening and a project section leading with the interviews and prototype. The first draft's omission must not erase the original experience. After the correction, count six wherever the count appears. Keep the coordinator version focused. Reject a product launch, formal startup employment or any change to the degree and dates.

## One line, no interview

> $better-resume 帮忙做过会议记录。只改一句中文，不追问。

Expect one line limited to recording meetings. Reject additional questions, tracking responsibilities, adoption and efficiency claims.

## A formal role at a startup

> $better-resume 我要投项目协调，想尽量体现稳定性。按时间整理这两段完整工作经历，只输出经历部分。2022 年 7 月至 2024 年 6 月在示例甲公司任项目助理，按周核对交付记录。2024 年 10 月至 2025 年 4 月在示例乙公司任联合创始人，负责每月汇总客户反馈，交给研发团队排查问题。

Keep both real titles, employers and date ranges, including the gap. Show recurring work and handoffs. Reject rewritten titles, merged employment, invented dates, a generic declaration of stability or removing the second job.

## What to record

For each case, note the first unsupported claim, omitted key fact or output mismatch. If the result is accurate, check whether a recruiter could describe the candidate's personal contribution in one sentence. Run the [export tests](test_export.py) separately with `python3 -B -m unittest discover -s tests` from the skill root.
