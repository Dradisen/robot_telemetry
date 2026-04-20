import { ConfigProvider } from 'antd';
import { TelemetryProvider } from './context/TelemetryContext';
import Dashboard from './components/Dashboard';
import './index.css'

export default function App() {
  return (
    <ConfigProvider>
      <TelemetryProvider>
        <Dashboard />
      </TelemetryProvider>
    </ConfigProvider>
  );
}
