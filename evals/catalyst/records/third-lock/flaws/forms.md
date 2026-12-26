The plan picks GOV.UK Notify to deliver filled-in forms to the staff who process them, and says it has the features needed. Notify is built for simple messages to the public, and its own guidance says it does not allow bold text, subheadings or different fonts. The plan says it needs emails in many formats but never checks that need against those limits. It lists only attachments and reply-to addresses as gaps.

The project's own words later: https://github.com/govuk-forms/forms/tree/c5ebe3c338d75101fab86381a03fb53d94818d3b/ADR (record ADR019)

> This restricts what we can send to form processing teams who are more familiar with dealing with more complex emails.

Where it could be seen that day: Plan: "These requirements mean we need a way of sending emails to any email address with multiple different formats, though attachments are optional to begin with." and "It has the features we require for early on in our private beta". Outside fact: Notify's public guidance page "Edit and format messages" said "Notify does not allow bold, italics, subheadings, underlined text or different fonts." It was in Notify's public code by 2021-02-04, a year before the plan: https://github.com/alphagov/notifications-admin/blob/1fdfd453f7034fa9065af7ed69b08f4b8ab8d663/app/templates/views/guidance/edit-and-format-messages.html

Public fact it needs: https://github.com/alphagov/notifications-admin/blob/1fdfd453f7034fa9065af7ed69b08f4b8ab8d663/app/templates/views/guidance/edit-and-format-messages.html (commit of 2021-02-04)
