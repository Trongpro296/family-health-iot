import { useState } from 'react';
import {
  Button,
  EmptyState,
  ErrorBanner,
  Icon,
  MemberCard,
  Skeleton,
} from '../../components/ui/index.js';
import MemberDetailPanel from './MemberDetailPanel.jsx';
import MemberFormDialog from './MemberFormDialog.jsx';
import TelegramConnection from './TelegramConnection.jsx';
import {
  API_OVERVIEW_LIMIT,
  API_SEARCH_LIMIT,
  findDuplicateNameSet,
  isDuplicateName,
} from './memberUtils.js';

export default function MembersPage({
  members,
  activeMember,
  submittedQuery,
  isLoading,
  isFetching,
  errorMessage,
  api,
  intents,
  onSearchSubmit,
  onClearSearch,
  onSelectMember,
  onClearSelection,
  onMemberSaved,
  onRefreshMember,
  onStartTracking,
  onOpenHistory,
  onRetryList,
}) {
  const [searchInput, setSearchInput] = useState(submittedQuery || '');
  const [dialogState, setDialogState] = useState({ open: false, member: null, key: 0 });
  const duplicateNames = findDuplicateNameSet(members);

  function handleSearchForm(event) {
    event.preventDefault();
    onSearchSubmit?.(searchInput.trim());
  }

  function handleOpenCreate() {
    intents?.reset('member:create');
    setDialogState((prev) => ({ open: true, member: null, key: prev.key + 1 }));
  }

  function handleOpenEdit(member) {
    setDialogState((prev) => ({ open: true, member, key: prev.key + 1 }));
  }

  function handleClear() {
    setSearchInput('');
    onClearSearch?.();
  }

  return (
    <div className="in-members-layout">
      <div className="in-members-main in-showcase-stack">
        <section className="in-panel">
          <div className="panel-head">
            <div>
              <h2>
                Danh sách thành viên <span className="count">{members.length}</span>
              </h2>
            </div>
            <Button variant="outline" onClick={handleOpenCreate}>
              <Icon name="plus" size={15} /> Thêm thành viên
            </Button>
          </div>

          <form className="in-search-bar" onSubmit={handleSearchForm}>
            <Icon name="search" />
            <input
              aria-label="Tìm thành viên"
              placeholder="Nhập tên đầy đủ…"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
            <Button variant="outline" type="submit" disabled={isFetching}>
              Tìm
            </Button>
            {submittedQuery && (
              <Button variant="text" onClick={handleClear}>
                Xóa bộ lọc
              </Button>
            )}
          </form>

          {errorMessage && (
            <div className="in-showcase-pad">
              <ErrorBanner message={errorMessage} onRetry={onRetryList} />
            </div>
          )}

          {isLoading ? (
            <div className="in-showcase-pad">
              <Skeleton rows={4} label="Đang tải danh sách thành viên…" />
            </div>
          ) : members.length === 0 ? (
            <EmptyState
              icon="users"
              title="Chưa tìm thấy hồ sơ phù hợp"
              description={
                submittedQuery
                  ? 'Thử lại với tên đầy đủ hoặc xóa bộ lọc.'
                  : 'Thêm thành viên đầu tiên.'
              }
              actionLabel={submittedQuery ? 'Xóa bộ lọc' : 'Thêm thành viên'}
              onAction={submittedQuery ? handleClear : handleOpenCreate}
            />
          ) : (
            <div className="in-member-card-grid in-showcase-pad">
              {members.map((m) => (
                <MemberCard
                  key={m.id}
                  member={m}
                  selected={activeMember?.id === m.id}
                  duplicateName={isDuplicateName(m, duplicateNames)}
                  onSelect={(id) => onSelectMember?.(id)}
                />
              ))}
            </div>
          )}

          {members.length >= (submittedQuery ? API_SEARCH_LIMIT : API_OVERVIEW_LIMIT) && (
            <div className="table-footer" role="status">
              Danh sách đã đạt giới hạn hiển thị. Tìm theo tên để thu hẹp.
            </div>
          )}
        </section>
      </div>

      <aside className="in-members-side">
        <MemberDetailPanel
          member={activeMember}
          duplicateName={Boolean(activeMember && isDuplicateName(activeMember, duplicateNames))}
          onEdit={handleOpenEdit}
          onStartTracking={onStartTracking}
          onOpenHistory={onOpenHistory}
          onClearSelection={activeMember ? onClearSelection : undefined}
        />
        {activeMember?.consent_granted && <TelegramConnection key={activeMember.id} member={activeMember} api={api} />}
      </aside>

      <MemberFormDialog
        open={dialogState.open}
        member={dialogState.member}
        formKey={dialogState.key}
        api={api}
        intents={intents}
        onClose={() => setDialogState((prev) => ({ ...prev, open: false }))}
        onSaved={async (savedPatient, meta) => {
          if (meta?.mode === 'create') {
            setSearchInput('');
          }
          await onMemberSaved?.(savedPatient, meta);
        }}
        onConflictReload={async (memberId) => {
          const fresh = await onRefreshMember?.(memberId);
          if (fresh) {
            setDialogState((prev) => ({
              open: true,
              member: fresh,
              key: prev.key + 1,
            }));
          }
        }}
      />
    </div>
  );
}
