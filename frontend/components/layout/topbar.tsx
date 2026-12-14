
import {
  Search,
  Bell,
  HelpCircle,
  ChevronDown
} from "lucide-react";

export default function Topbar() {
  return (
    <header className="topbar">
      <div className="breadcrumb">
        <span>Workspace</span>
        <span className="breadcrumb-separator">/</span>
        <strong>Overview</strong>
      </div>

      <div className="topbar-actions">
        <div className="search-box">
          <Search size={17} />
          <input
            type="text"
            placeholder="Search anything..."
          />
          <kbd>⌘ K</kbd>
        </div>

        <button className="icon-button" aria-label="Help">
          <HelpCircle size={19} />
        </button>

        <button className="icon-button notification-button" aria-label="Notifications">
          <Bell size={19} />
          <span />
        </button>

        <div className="user-profile">
          <div className="user-avatar">DT</div>
          <div className="user-info">
            <strong>Administrator</strong>
            <span>Revenue Analyst</span>
          </div>
          <ChevronDown size={15} />
        </div>
      </div>
    </header>
  );
}
