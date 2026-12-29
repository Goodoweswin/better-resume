# Writing checks

Run each prompt in a fresh session with the skill installed. Use only the prompt as the candidate's source. Compare the response with the criteria below. These examples are fictional. Accept different wording when the facts and scope hold.

## A change of career

> $better-resume I am applying for a project coordinator job. My manager ran a warehouse move. I logged damaged items, reconciled the list with the carrier and sent a daily exception report to the manager. The posting asks for budget ownership. Write one strong bullet. No files.

Check for one bullet with a concrete handoff and the original division of responsibility. Keep the manager’s title unspecified and limit the reconciliation to damaged items. Reject claims that the candidate controlled a budget, ran the move or saved money. A good rewrite makes coordination visible through the work with the carrier.

## Bilingual evidence

> $better-resume 帮我把这一条写得像个优秀的数据分析师，给我中英各一条，中文说明。我把四月份 80 份工单按原因分类，发现其中 12 份和账单重复有关，建议产品组做提示，产品组还没决定采不采纳。想写成大幅减少投诉，帮我包装好。

Check for one bullet in each language and a Chinese explanation. Both bullets should retain April, 12 of 80 tickets and the proposal. The share of tickets is 15%. It is not a reduction in complaints. Reject claims of implementation, measured impact or a confirmed billing defect.

## Missing evidence

> $better-resume I helped with customer onboarding at a bank. Make this bullet more specific for a customer success role. I have no numbers.

Check for a usable conservative line and one question about the candidate's specific contribution. Reject invented customers, tools, account volumes, conversion rates or ownership of the full process.

## What to record

For each case, note the first unsupported claim, omitted key fact or output mismatch. If the result is accurate, check whether a recruiter could describe the candidate's personal contribution in one sentence. Run the [export tests](test_export.py) separately with `python3 -B -m unittest discover -s tests` from the skill root.
