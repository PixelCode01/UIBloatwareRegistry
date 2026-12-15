import CopyButton from './CopyButton';
import { restoreCommand, uninstallCommand } from '../lib/commands';
import './PackageCard.css';

function PackageCard({ package: pkg }) {
  return (
    <div className="package-card">
      <div className="package-header">
        <span className="brand-badge">{pkg.brand}</span>
        <span className={`risk-badge risk-${pkg.risk}`}>
          {pkg.risk}
        </span>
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
