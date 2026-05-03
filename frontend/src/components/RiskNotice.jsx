export default function RiskNotice() {
  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-xs text-amber-800 leading-relaxed">
      <strong>风险提示：</strong>
      当前估算仅基于基金最近一期公开披露的前十大持仓，未覆盖基金全部持仓、调仓变化、债券资产、港股资产、现金资产和费用因素，因此仅供趋势参考，不代表基金公司正式净值。
    </div>
  )
}
