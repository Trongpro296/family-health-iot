import { Component } from 'react';
import Button from './Button.jsx';

// A failed chunk must not remove the shell, navigation or logout control.
export default class RouteLoadBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() { return { failed: true }; }

  render() {
    if (!this.state.failed) return this.props.children;
    return <div className="in-error-banner" role="alert">
      <div><strong>Chưa tải được màn hình</strong><p>Kiểm tra kết nối rồi tải lại trang, hoặc chọn mục khác trong menu. Dữ liệu đã lưu vẫn được giữ.</p></div>
      <Button variant="outline" onClick={() => window.location.reload()}>Tải lại trang</Button>
    </div>;
  }
}
