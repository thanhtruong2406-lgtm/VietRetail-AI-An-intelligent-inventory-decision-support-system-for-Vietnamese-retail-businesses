import { useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { useApp } from '../context/AppContext.jsx';
import { DATES, displayDate } from '../utils/contract.js';
import { CloseIcon, SearchIcon, StoreIcon, TagIcon } from './Icons.jsx';
import { Empty, RequestState } from './States.jsx';

export function Filters() {
  const { selection, stores, products, setStore, setItem } = useApp();
  const { pathname } = useLocation();
  const [search, setSearch] = useState('');
  const searchInputRef = useRef(null);

  const isOverview = pathname === '/';
  const normalizedQuery = search.trim().toLowerCase();
  const productList = products.status === 'success' && products.data?.products ? products.data.products : [];
  const selectedProduct = productList.find((p) => p.item_id === selection.item_id) || null;
  const matchedProducts = normalizedQuery
    ? productList.filter((p) => p.item_id.toLowerCase().includes(normalizedQuery))
    : productList;
  const selectedOutsideSearch = Boolean(
    normalizedQuery && selectedProduct && !matchedProducts.some((p) => p.item_id === selectedProduct.item_id)
  );
  const canSearch = products.status === 'success' && productList.length > 0;

  const handleStoreChange = (nextStore) => {
    setSearch('');
    setStore(nextStore);
  };

  const handleClearSearch = () => {
    setSearch('');
    searchInputRef.current?.focus();
  };

  return (
    <section className="panel space-y-4" aria-label="Bộ lọc dùng chung">
      <div className="flex flex-col gap-2 border-b border-slate-100 pb-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-sm font-semibold text-slate-900">Bộ lọc Store &amp; SKU dùng chung</h2>
          {selectedProduct ? (
            <span className="inline-flex flex-wrap items-center gap-1.5 rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-medium text-teal-900 ring-1 ring-inset ring-teal-600/20">
              <TagIcon className="h-3.5 w-3.5 text-brand" />
              <span>SKU đang chọn:</span>
              <strong className="font-semibold">{selectedProduct.item_id}</strong>
              {selectedProduct.cat_id && <span className="text-teal-700">· {selectedProduct.cat_id}</span>}
              {selectedProduct.dept_id && <span className="text-teal-700">· {selectedProduct.dept_id}</span>}
            </span>
          ) : (
            <span className="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600">
              {selection.store_id ? 'Đang chờ chọn SKU hợp lệ' : 'Chưa chọn cửa hàng'}
            </span>
          )}
        </div>
        {isOverview && (
          <p className="text-xs font-medium text-teal-800 bg-teal-50/70 rounded-lg px-2.5 py-1 border border-teal-200/70">
            Trang này hiển thị toàn hệ thống; lựa chọn cửa hàng/SKU dùng cho các trang chi tiết
          </p>
        )}
      </div>

      <div className="grid gap-4 lg:grid-cols-12">
        {/* Store Selector */}
        <div className="lg:col-span-4">
          <label htmlFor="store" className="field-label">
            Cửa hàng (store_id)
          </label>
          <RequestState result={stores}>
            {(d) =>
              d.stores.length === 0 ? (
                <Empty message="Chưa có cửa hàng nào trong danh mục." />
              ) : (
                <div className="relative">
                  <select
                    id="store"
                    value={selection.store_id}
                    onChange={(e) => handleStoreChange(e.target.value)}
                    className="min-h-[42px]"
                  >
                    <option value="" disabled>
                      Chọn cửa hàng
                    </option>
                    {d.stores.map((s) => (
                      <option key={s.store_id} value={s.store_id}>
                        {s.store_id}
                      </option>
                    ))}
                  </select>
                  <p className="mt-1.5 flex items-center gap-1.5 text-xs text-slate-500">
                    <StoreIcon className="h-3.5 w-3.5 text-slate-400" />
                    <span>{d.stores.length} cửa hàng khả dụng · Đổi store sẽ reset SKU và ngày</span>
                  </p>
                </div>
              )
            }
          </RequestState>
        </div>

        {/* SKU Search + Select */}
        <div className="lg:col-span-8">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label htmlFor="sku-search" className="field-label">
                Tìm mã SKU
              </label>
              <div className="relative">
                <span className="pointer-events-none absolute inset-y-0 left-3 flex items-center text-slate-400">
                  <SearchIcon className="h-4 w-4" />
                </span>
                <input
                  ref={searchInputRef}
                  id="sku-search"
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  disabled={!canSearch}
                  placeholder={
                    products.status === 'loading'
                      ? 'Đang tải danh mục SKU…'
                      : !selection.store_id
                        ? 'Chọn cửa hàng trước để tìm SKU'
                        : 'Tìm mã SKU (không phân biệt hoa/thường)'
                  }
                  className="min-h-[42px] pl-9 pr-10"
                />
                {search && (
                  <button
                    type="button"
                    onClick={handleClearSearch}
                    aria-label="Xóa từ khóa tìm kiếm"
                    title="Xóa từ khóa"
                    className="absolute inset-y-1.5 right-1.5 inline-flex w-8 items-center justify-center rounded-md text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                  >
                    <CloseIcon className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>
              {canSearch && (
                <p className="mt-1.5 text-xs text-slate-500" role="status" aria-live="polite">
                  {normalizedQuery ? (
                    matchedProducts.length > 0 ? (
                      <span>
                        Kết quả tìm kiếm:{' '}
                        <strong className="font-semibold text-slate-800">{matchedProducts.length}</strong> /{' '}
                        {productList.length} SKU
                      </span>
                    ) : (
                      <span className="font-medium text-amber-800">
                        Không tìm thấy SKU khớp &ldquo;{search.trim()}&rdquo; (0 / {productList.length})
                      </span>
                    )
                  ) : (
                    <span>Tìm trên {productList.length} SKU của cửa hàng {selection.store_id}</span>
                  )}
                </p>
              )}
            </div>

            <div>
              <label htmlFor="sku-select" className="field-label">
                Sản phẩm đang chọn (item_id)
              </label>
              <RequestState result={products} idleMessage="Chọn cửa hàng trước để hiển thị danh sách SKU.">
                {(d) =>
                  d.products.length === 0 ? (
                    <Empty message="Cửa hàng này chưa có SKU nào trong danh mục." />
                  ) : (
                    <>
                      <select
                        id="sku-select"
                        aria-label="Sản phẩm"
                        value={selection.item_id}
                        onChange={(e) => setItem(e.target.value)}
                        className="min-h-[42px]"
                      >
                        <option value="" disabled>
                          Chọn sản phẩm
                        </option>
                        {!normalizedQuery ? (
                          d.products.map((p) => (
                            <option key={p.item_id} value={p.item_id}>
                              {p.item_id}
                            </option>
                          ))
                        ) : (
                          <>
                            <optgroup label={`Kết quả tìm kiếm (${matchedProducts.length})`}>
                              {matchedProducts.length > 0 ? (
                                matchedProducts.map((p) => (
                                  <option key={p.item_id} value={p.item_id}>
                                    {p.item_id}
                                  </option>
                                ))
                              ) : (
                                <option value="__no_match__" disabled>
                                  Không tìm thấy SKU
                                </option>
                              )}
                            </optgroup>
                            {selectedOutsideSearch && (
                              <optgroup label="Đang giữ lựa chọn hiện tại">
                                <option value={selectedProduct.item_id}>
                                  {selectedProduct.item_id} (đang chọn)
                                </option>
                              </optgroup>
                            )}
                          </>
                        )}
                      </select>
                      {normalizedQuery && matchedProducts.length === 0 && (
                        <p className="mt-1.5 text-xs text-slate-600">
                          Tìm kiếm không làm thay đổi SKU đang phân tích
                          {selectedProduct ? ` (${selectedProduct.item_id})` : ''}.
                        </p>
                      )}
                    </>
                  )
                }
              </RequestState>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export function DateFilter({ label = 'Ngày dự báo / SHAP Local', helperText, className = '' }) {
  const { selection, setDate } = useApp();
  return (
    <div className={className}>
      <label htmlFor="forecast-date" className="field-label">
        {label}
      </label>
      <select
        id="forecast-date"
        value={selection.date}
        onChange={(e) => setDate(e.target.value)}
        className="min-h-[42px]"
      >
        {DATES.map((d, index) => (
          <option key={d} value={d}>
            {displayDate(d)} (Ngày {index + 1}/28)
          </option>
        ))}
      </select>
      {helperText && <p className="mt-1.5 text-xs text-slate-500">{helperText}</p>}
    </div>
  );
}
