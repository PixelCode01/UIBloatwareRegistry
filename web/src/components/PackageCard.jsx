import CopyButton from './CopyButton';
import { restoreCommand, uninstallCommand } from '../lib/commands';
import './PackageCard.css';

function PackageCard({ package: pkg, selected, onToggle }) {
  return (
    <div className={`package-card${selected ? ' selected' : ''}`}>
      <div className="package-header">
        <span className="brand-badge">{pkg.brand}</span>
        <span className={`risk-badge risk-${pkg.risk}`}>
          {pkg.risk}
        </span>
        <label className="select-toggle">
          <input type="checkbox" checked={selected} onChange={() => onToggle(pkg.package)} />
          Select
        </label>
      </div>

      <h3 className="package-name">{pkg.package}</h3>

      {pkg.category && <p className="package-category">{pkg.category}</p>}

      {pkg.description && (
        <p className="package-description">{pkg.description}</p>
      )}

      <div className="package-footer">
        <CopyButton text={uninstallCommand(pkg.package)} label="Copy uninstall command" />
        <CopyButton text={restoreCommand(pkg.package)} label="Copy restore command" className="secondary" />
      </div>
    </div>
  );
}

export default PackageCard;
