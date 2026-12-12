import { AlertIcon } from './Icons.jsx';

const ERROR_HINTS = {
  NETWORK_ERROR: 'Không thể kết nối tới máy chủ API. Kiểm tra server đang chạy và thử lại.',
  TIMEOUT: 'Máy chủ phản hồi quá hạn (timeout). Kiểm tra tải hệ thống rồi thử lại.',
  SERVICE_UNAVAILABLE: 'Dịch vụ tạm thời chưa sẵn sàng (HTTP 503). Không sử dụng dữ liệu thay thế.',
  DATA_UNAVAILABLE: 'Không có dữ liệu hợp lệ cho phạm vi hoặc khóa đã chọn (HTTP 404).',
  EXPLANATION_UNAVAILABLE: 'Chưa có dữ liệu giải thích SHAP cho khóa và ngày đã chọn.',
  CONTRACT_MISMATCH: 'Phản hồi không khớp API Contract 1.1.0 hoặc chế độ dữ liệu hiện tại.',
};

export function Loading({ message = 'Đang tải dữ liệu…' }) {
  return (
    <div className="state flex items-center gap-3 border-slate-200 bg-slate-50/90 text-slate-700" role="status" aria-live="polite">
      <span
        className="inline-block h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-slate-300 border-t-brand"
        aria-hidden="true"
      />
      <span className="font-medium">{message}</span>
    </div>
  );
}

export function Empty({ message = 'Chưa có dữ liệu cho lựa chọn này.' }) {
  return (
    <div className="state flex items-start gap-2.5 border-dashed border-slate-300 bg-slate-50/60 text-slate-600" role="status">
      <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-slate-400" aria-hidden="true" />
      <span>{message}</span>
    </div>
  );
}

export function ErrorState({ error, retry }) {
  const code = error?.code || 'ERROR';
  const hint = ERROR_HINTS[code];
  return (
    <div className="state border-rose-200 bg-rose-50/90 text-rose-950" role="alert">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-rose-100 text-rose-700">
          <AlertIcon className="h-4 w-4" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="font-semibold text-rose-950">{error?.message || 'Không thể tải dữ liệu.'}</p>
          {hint && <p className="mt-1 text-xs leading-relaxed text-rose-800">{hint}</p>}
          <p className="mt-1.5 inline-flex flex-wrap items-center gap-1.5 rounded bg-rose-100/80 px-2 py-0.5 font-mono text-[11px] font-medium text-rose-800 break-all">
            <span>{code}</span>
            {error?.status ? <span>· HTTP {error.status}</span> : null}
          </p>
          {retry && (
            <div className="mt-3">
              <button type="button" className="button" onClick={retry}>
                Thử lại
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function RequestState({ result, children, idleMessage, loadingMessage }) {
  if (result.status === 'loading') return <Loading message={loadingMessage} />;
  if (result.status === 'error') return <ErrorState error={result.error} retry={result.retry} />;
  if (result.status !== 'success' || result.data == null) return <Empty message={idleMessage} />;
  return children(result.data);
}
