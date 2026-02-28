"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Notification Service - Email and Telegram notifications for pipeline events
"""
import smtplib
import requests
import json
from typing import Dict, List, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Send notifications via Email and Telegram for pipeline events.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize notification service.

        Args:
            config: Configuration dictionary with notification settings
        """
        self.config = config or {}
        self.notification_config = self.config.get('notifications', {})
        self.enabled = self.notification_config.get('enabled', False)

        # Email configuration
        self.email_config = self.notification_config.get('email', {})
        self.email_enabled = self.email_config.get('enabled', False)

        # Telegram configuration
        self.telegram_config = self.notification_config.get('telegram', {})
        self.telegram_enabled = self.telegram_config.get('enabled', False)

        # ROI milestones
        self.roi_config = self.notification_config.get('roi_milestones', {})

    def send_notification(
        self,
        event_type: str,
        subject: str,
        message: str,
        analysis_results: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        attachments: Optional[List[Path]] = None
    ) -> Dict[str, bool]:
        """
        Send notification via configured channels.

        Args:
            event_type: Type of event (pipeline_start, pipeline_completion, pipeline_failure, etc.)
            subject: Notification subject/title
            message: Notification message body
            analysis_results: Optional analysis results to include
            metadata: Optional pipeline metadata
            attachments: Optional file attachments (for email)

        Returns:
            Dictionary with success status for each channel
        """
        if not self.enabled:
            logger.debug("Notifications disabled")
            return {'email': False, 'telegram': False, 'reason': 'disabled'}

        results = {
            'email': False,
            'telegram': False,
            'timestamp': datetime.now().isoformat()
        }

        # Check if this event type should trigger notifications
        email_triggers = self.email_config.get('triggers', {})
        telegram_triggers = self.telegram_config.get('triggers', {})

        # Send email if enabled and triggered
        if self.email_enabled and email_triggers.get(event_type, False):
            try:
                self._send_email(
                    subject=subject,
                    message=message,
                    analysis_results=analysis_results,
                    metadata=metadata,
                    attachments=attachments
                )
                results['email'] = True
                logger.info(f"Email notification sent for {event_type}")
            except Exception as e:
                results['email_error'] = str(e)
                logger.error(f"Failed to send email notification: {e}")

        # Send Telegram if enabled and triggered
        if self.telegram_enabled and telegram_triggers.get(event_type, False):
            try:
                self._send_telegram(
                    message=message,
                    analysis_results=analysis_results,
                    metadata=metadata
                )
                results['telegram'] = True
                logger.info(f"Telegram notification sent for {event_type}")
            except Exception as e:
                results['telegram_error'] = str(e)
                logger.error(f"Failed to send Telegram notification: {e}")

        return results

    def _send_email(
        self,
        subject: str,
        message: str,
        analysis_results: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        attachments: Optional[List[Path]] = None
    ) -> bool:
        """
        Send email notification.

        Args:
            subject: Email subject
            message: Email body
            analysis_results: Optional analysis results
            metadata: Optional metadata
            attachments: Optional attachments

        Returns:
            True if sent successfully
        """
        if not self.email_enabled:
            return False

        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{self.email_config.get('from_name', 'Analytics Pipeline')} <{self.email_config.get('from_email', '')}>"
        msg['To'] = ', '.join(self.email_config.get('recipients', []))
        msg['Subject'] = subject

        # Enhance message with analysis data if provided
        html_message = self._create_email_html(message, analysis_results, metadata)

        # Attach plain text and HTML versions
        msg.attach(MIMEText(message, 'plain'))
        msg.attach(MIMEText(html_message, 'html'))

        # Add attachments if provided
        if attachments:
            for file_path in attachments:
                try:
                    with open(file_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename="{file_path.name}"'
                        )
                        msg.attach(part)
                except Exception as e:
                    logger.warning(f"Failed to attach {file_path}: {e}")

        # Send email
        try:
            server = smtplib.SMTP(
                self.email_config.get('smtp_server', 'smtp.gmail.com'),
                self.email_config.get('smtp_port', 587)
            )

            if self.email_config.get('use_tls', True):
                server.starttls()

            server.login(
                self.email_config.get('smtp_user', ''),
                self.email_config.get('smtp_password', '')
            )

            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            raise

    def _create_email_html(
        self,
        base_message: str,
        analysis_results: Optional[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]]
    ) -> str:
        """Create HTML email with analysis summary."""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
                .metric {{ display: inline-block; margin: 10px; padding: 15px; background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #667eea; }}
                .metric-label {{ font-size: 12px; color: #666; }}
                .insight {{ background: #e8f4f8; padding: 10px; margin: 10px 0; border-left: 4px solid #667eea; border-radius: 4px; }}
                .footer {{ background: #333; color: white; padding: 15px; text-align: center; border-radius: 0 0 8px 8px; font-size: 12px; }}
                .status-success {{ color: #28a745; }}
                .status-failure {{ color: #dc3545; }}
                table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background: #667eea; color: white; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Data Analytics Pipeline</h1>
                    <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                <div class="content">
                    <p>{base_message}</p>
        """

        # Add analysis summary if available
        if analysis_results:
            html += "<h2>📈 Analysis Summary</h2>"

            # Key metrics
            kpi_summary = analysis_results.get('kpi_summary', {})
            if kpi_summary:
                html += "<div>"
                for kpi, stats in list(kpi_summary.items())[:4]:
                    html += f"""
                    <div class="metric">
                        <div class="metric-value">{stats.get('total', 0):,.0f}</div>
                        <div class="metric-label">{kpi.replace('_', ' ').title()}</div>
                    </div>
                    """
                html += "</div>"

            # Insights
            insights = analysis_results.get('business_insights', [])
            if insights:
                html += "<h3>Key Insights</h3>"
                for insight in insights[:5]:
                    html += f"<div class='insight'>💡 {insight}</div>"

            # Data quality
            dq = analysis_results.get('data_quality', {})
            if dq:
                quality_score = 100 - dq.get('missing_pct', 0) - dq.get('duplicate_pct', 0)
                html += f"""
                <h3>Data Quality</h3>
                <table>
                    <tr><th>Metric</th><th>Value</th></tr>
                    <tr><td>Quality Score</td><td class='{"status-success" if quality_score > 80 else "status-failure"}'>{quality_score:.1f}/100</td></tr>
                    <tr><td>Missing Data</td><td>{dq.get('missing_pct', 0):.1f}%</td></tr>
                    <tr><td>Duplicates</td><td>{dq.get('duplicate_pct', 0):.1f}%</td></tr>
                </table>
                """

        # Add metadata if available
        if metadata:
            exec_info = metadata.get('execution', {})
            if exec_info:
                html += f"""
                <h2>⚙️ Pipeline Execution</h2>
                <table>
                    <tr><th>Property</th><th>Value</th></tr>
                    <tr><td>Status</td><td class='{"status-success" if exec_info.get("status") == "completed" else "status-failure"}'>{exec_info.get('status', 'unknown')}</td></tr>
                    <tr><td>Duration</td><td>{exec_info.get('duration_seconds', 0):.1f} seconds</td></tr>
                    <tr><td>Completed</td><td>{exec_info.get('completed_at', 'N/A')}</td></tr>
                </table>
                """

        html += """
                </div>
                <div class="footer">
                    <p>This is an automated message from the Data Analytics Pipeline</p>
                    <p>For questions, contact your analytics team</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def _send_telegram(
        self,
        message: str,
        analysis_results: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Send Telegram notification.

        Args:
            message: Message text
            analysis_results: Optional analysis results
            metadata: Optional metadata

        Returns:
            True if sent successfully
        """
        if not self.telegram_enabled:
            return False

        bot_token = self.telegram_config.get('bot_token', '')
        if not bot_token:
            logger.error("Telegram bot token not configured")
            return False

        chat_ids = self.telegram_config.get('chat_ids', [])
        if not chat_ids:
            logger.error("No Telegram chat IDs configured")
            return False

        # Format message for Telegram
        formatted_message = self._format_telegram_message(message, analysis_results, metadata)

        # Send to each chat
        for chat_id in chat_ids:
            try:
                url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                data = {
                    'chat_id': chat_id,
                    'text': formatted_message,
                    'parse_mode': 'HTML'
                }

                response = requests.post(url, json=data, timeout=30)
                response.raise_for_status()

                logger.info(f"Telegram sent to chat {chat_id}")

            except Exception as e:
                logger.error(f"Failed to send Telegram to chat {chat_id}: {e}")
                raise

        return True

    def _format_telegram_message(
        self,
        base_message: str,
        analysis_results: Optional[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]]
    ) -> str:
        """Format message for Telegram with HTML."""
        message = f"<b>📊 Data Analytics Pipeline</b>\n"
        message += f"<i>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>\n\n"
        message += f"{base_message}\n\n"

        # Add analysis summary if available
        if analysis_results and self.telegram_config.get('include_summary', True):
            message += "<b>📈 Analysis Summary</b>\n"

            # Key metrics
            kpi_summary = analysis_results.get('kpi_summary', {})
            if kpi_summary and self.telegram_config.get('include_key_metrics', True):
                message += "\n<b>Key Metrics:</b>\n"
                for kpi, stats in list(kpi_summary.items())[:5]:
                    total = stats.get('total', 0)
                    message += f"• {kpi.replace('_', ' ').title()}: {total:,.0f}\n"

            # Insights
            insights = analysis_results.get('business_insights', [])
            if insights:
                max_insights = self.telegram_config.get('max_insights_in_message', 5)
                message += "\n<b>Key Insights:</b>\n"
                for insight in insights[:max_insights]:
                    message += f"💡 {insight}\n"

            # Data quality
            dq = analysis_results.get('data_quality', {})
            if dq:
                quality_score = 100 - dq.get('missing_pct', 0) - dq.get('duplicate_pct', 0)
                message += f"\n<b>Data Quality:</b>\n"
                message += f"• Score: {quality_score:.1f}/100\n"
                message += f"• Missing: {dq.get('missing_pct', 0):.1f}%\n"
                message += f"• Duplicates: {dq.get('duplicate_pct', 0):.1f}%\n"

        # Add execution info if available
        if metadata:
            exec_info = metadata.get('execution', {})
            if exec_info:
                status = exec_info.get('status', 'unknown')
                duration = exec_info.get('duration_seconds', 0)
                status_emoji = "✅" if status == "completed" else "❌"
                message += f"\n{status_emoji} <b>Status:</b> {status.title()}\n"
                message += f"⏱️ <b>Duration:</b> {duration:.1f}s\n"

        return message

    def notify_pipeline_start(self, data_path: str, metadata: Dict[str, Any]) -> Dict[str, bool]:
        """Send pipeline start notification."""
        subject = f"🚀 Pipeline Started - {Path(data_path).name}"
        message = f"Data analysis pipeline has started processing: {data_path}"
        return self.send_notification('pipeline_start', subject, message, metadata=metadata)

    def notify_pipeline_completion(
        self,
        artifact_path: Path,
        analysis_results: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, bool]:
        """Send pipeline completion notification."""
        subject = f"✅ Pipeline Completed - {datetime.now().strftime('%Y-%m-%d')}"
        message = f"Data analysis pipeline completed successfully!\n\nArtifact path: {artifact_path}"
        return self.send_notification(
            'pipeline_completion',
            subject,
            message,
            analysis_results=analysis_results,
            metadata=metadata
        )

    def notify_pipeline_failure(
        self,
        error: str,
        metadata: Dict[str, Any]
    ) -> Dict[str, bool]:
        """Send pipeline failure notification."""
        subject = f"❌ Pipeline Failed - {datetime.now().strftime('%Y-%m-%d')}"
        message = f"Data analysis pipeline failed with error:\n\n{error}"
        return self.send_notification('pipeline_failure', subject, message, metadata=metadata)

    def notify_quality_threshold_breach(
        self,
        quality_metrics: Dict[str, Any],
        thresholds: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, bool]:
        """Send notification when quality thresholds are breached."""
        subject = f"⚠️ Data Quality Alert"
        message = "Data quality thresholds breached:\n\n"

        if quality_metrics.get('missing_pct', 0) > thresholds.get('missing_data_pct', 10):
            message += f"• Missing data: {quality_metrics['missing_pct']:.1f}% (threshold: {thresholds['missing_data_pct']}%)\n"

        if quality_metrics.get('duplicate_pct', 0) > thresholds.get('duplicate_pct', 5):
            message += f"• Duplicates: {quality_metrics['duplicate_pct']:.1f}% (threshold: {thresholds['duplicate_pct']}%)\n"

        return self.send_notification('quality_threshold_breach', subject, message, metadata=metadata)

    def notify_anomaly_detected(
        self,
        anomaly_summary: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, bool]:
        """Send notification when anomalies are detected."""
        subject = f"🚨 Anomaly Detection Alert"
        message = f"Anomalies detected in data:\n\n"
        message += f"• Total anomalies: {anomaly_summary.get('total_anomalies_detected', 0)}\n"
        message += f"• Anomaly rate: {anomaly_summary.get('anomaly_rate', 0):.1f}%\n"

        affected = anomaly_summary.get('columns_with_anomalies', [])
        if affected:
            message += f"• Affected columns: {', '.join(affected[:5])}"

        return self.send_notification('anomaly_detected', subject, message, metadata=metadata)

    def notify_roi_milestone(
        self,
        project_id: str,
        roi_pct: float,
        milestone_pct: int
    ) -> Dict[str, bool]:
        """Send notification when ROI milestone is reached."""
        subject = f"🎯 ROI Milestone Achieved!"
        message = f"Project {project_id} has reached {milestone_pct}% ROI!\n\nCurrent ROI: {roi_pct:.1f}%"
        return self.send_notification('roi_milestone', subject, message)
