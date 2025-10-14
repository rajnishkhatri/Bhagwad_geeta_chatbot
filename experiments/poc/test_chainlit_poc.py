"""Tests for chainlit_poc.py - Retroactive TDD (Option B)."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import chainlit_poc


class TestOnChatStart:
    """Test @on_chat_start handler."""

    @pytest.mark.asyncio
    async def test_should_send_welcome_message_when_chat_starts(self):
        """on_chat_start should send welcome message to user."""
        with patch("chainlit.Message") as mock_message_class:
            mock_message = MagicMock()
            mock_message.send = AsyncMock()
            mock_message_class.return_value = mock_message

            await chainlit_poc.on_chat_start()

            # Verify Message was created
            mock_message_class.assert_called_once()

            # Verify content contains expected text
            call_kwargs = mock_message_class.call_args[1]
            assert "content" in call_kwargs
            assert "Chainlit POC" in call_kwargs["content"]
            assert "step visualization" in call_kwargs["content"]

            # Verify message was sent
            mock_message.send.assert_called_once()


class TestOnMessage:
    """Test @on_message handler."""

    @pytest.mark.asyncio
    async def test_should_create_two_steps_when_message_received(self):
        """on_message should create step_a and step_b."""
        mock_message = MagicMock()
        mock_message.content = "test query"

        mock_step_a = MagicMock()
        mock_step_a.send = AsyncMock()
        mock_step_a.update = AsyncMock()

        mock_step_b = MagicMock()
        mock_step_b.send = AsyncMock()
        mock_step_b.update = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            with patch("chainlit.Message") as mock_message_class:
                mock_final_msg = MagicMock()
                mock_final_msg.send = AsyncMock()
                mock_message_class.return_value = mock_final_msg

                await chainlit_poc.on_message(mock_message)

                # Verify both steps were sent
                mock_step_a.send.assert_called_once()
                mock_step_b.send.assert_called_once()

    @pytest.mark.asyncio
    async def test_should_update_step_a_with_input_and_output(self):
        """on_message should update step_a with input and output."""
        mock_message = MagicMock()
        mock_message.content = "test query"

        mock_step_a = MagicMock()
        mock_step_a.send = AsyncMock()
        mock_step_a.update = AsyncMock()

        mock_step_b = MagicMock()
        mock_step_b.send = AsyncMock()
        mock_step_b.update = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            with patch("chainlit.Message") as mock_message_class:
                mock_final_msg = MagicMock()
                mock_final_msg.send = AsyncMock()
                mock_message_class.return_value = mock_final_msg

                await chainlit_poc.on_message(mock_message)

                # Verify step_a.input was set
                assert mock_step_a.input == "Input: test query"

                # Verify step_a.output was set
                assert mock_step_a.output == "✅ Step A completed successfully"

                # Verify step_a.update was called (at least once)
                assert mock_step_a.update.call_count >= 1

    @pytest.mark.asyncio
    async def test_should_update_step_b_with_input_and_output(self):
        """on_message should update step_b with input and output."""
        mock_message = MagicMock()
        mock_message.content = "test query"

        mock_step_a = MagicMock()
        mock_step_a.send = AsyncMock()
        mock_step_a.update = AsyncMock()

        mock_step_b = MagicMock()
        mock_step_b.send = AsyncMock()
        mock_step_b.update = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            with patch("chainlit.Message") as mock_message_class:
                mock_final_msg = MagicMock()
                mock_final_msg.send = AsyncMock()
                mock_message_class.return_value = mock_final_msg

                await chainlit_poc.on_message(mock_message)

                # Verify step_b.input was set
                assert mock_step_b.input == "Input: Result from Step A"

                # Verify step_b.output was set
                assert mock_step_b.output == "✅ Step B completed successfully"

                # Verify step_b.update was called (at least once)
                assert mock_step_b.update.call_count >= 1

    @pytest.mark.asyncio
    async def test_should_send_final_message_when_workflow_complete(self):
        """on_message should send final completion message."""
        mock_message = MagicMock()
        mock_message.content = "test query"

        mock_step_a = MagicMock()
        mock_step_a.send = AsyncMock()
        mock_step_a.update = AsyncMock()

        mock_step_b = MagicMock()
        mock_step_b.send = AsyncMock()
        mock_step_b.update = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            with patch("chainlit.Message") as mock_message_class:
                mock_final_msg = MagicMock()
                mock_final_msg.send = AsyncMock()
                mock_message_class.return_value = mock_final_msg

                await chainlit_poc.on_message(mock_message)

                # Verify final message was created
                mock_message_class.assert_called_once()

                # Verify content includes query
                call_kwargs = mock_message_class.call_args[1]
                assert "content" in call_kwargs
                assert "test query" in call_kwargs["content"]
                assert "Workflow Completed" in call_kwargs["content"]

                # Verify message was sent
                mock_final_msg.send.assert_called_once()

    @pytest.mark.asyncio
    async def test_should_handle_empty_message_content(self):
        """on_message should handle empty message content gracefully."""
        mock_message = MagicMock()
        mock_message.content = ""

        mock_step_a = MagicMock()
        mock_step_a.send = AsyncMock()
        mock_step_a.update = AsyncMock()

        mock_step_b = MagicMock()
        mock_step_b.send = AsyncMock()
        mock_step_b.update = AsyncMock()

        with patch("chainlit.Step", side_effect=[mock_step_a, mock_step_b]):
            with patch("chainlit.Message") as mock_message_class:
                mock_final_msg = MagicMock()
                mock_final_msg.send = AsyncMock()
                mock_message_class.return_value = mock_final_msg

                # Should not raise exception
                await chainlit_poc.on_message(mock_message)

                # Verify steps were still updated
                assert mock_step_a.update.call_count >= 1
                assert mock_step_b.update.call_count >= 1
